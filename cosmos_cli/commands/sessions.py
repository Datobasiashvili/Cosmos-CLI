import json
import time
import click
import questionary

from datetime import datetime
from pathlib import Path
from cosmos_cli.api import CosmosClient
from cosmos_cli.config import BASE_URL
from cosmos_cli.auth import get_access_token
from cosmos_cli import ui
from tzlocal import get_localzone_name

from helpers.fmt import fmt, fmt_minutes

STATE_FILE = Path.home() / ".cosmos" / "active_session.json"
SLEEP_GAP = 10  # seconds; a bigger gap between ticks = computer slept
HEARTBEAT_EVERY = 5  # seconds
MAX_MINUTES = 240  # safety cap

def save_state(state: dict):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state))


def load_state():
    try:
        return json.loads(STATE_FILE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def clear_state():
    STATE_FILE.unlink(missing_ok=True)

def finish_session(client, state, end_ts: float, reason: str | None = None):
    minutes = round((end_ts - state["started_at"]) / 60)
    minutes = max(1, min(minutes, MAX_MINUTES))
    try:
        result = client.complete_session(
            state["course_id"], state["session_id"], minutes
        )
    except Exception as e:
        ui.error(f"Failed to complete session: {e}")
        return
    
    clear_state()
    if reason:
        ui.warning(reason)
    ui.success(
        f"Session completed: {minutes} min, +{result['xpEarned']} XP "
        f"(total {result['totalXp']})"
    )
    if result.get("levelUp"):
        ui.success(f"Level up! You are now level {result['level']}")


def run_timer(client, state):
    last_tick = time.time()
    ticks = 0
    try:
        while True:
            time.sleep(1)
            now = time.time()

            if not STATE_FILE.exists():  # completed from another terminal
                print()
                return

            if now - last_tick > SLEEP_GAP:  # computer slept
                print()
                finish_session(
                    client,
                    state,
                    end_ts=last_tick,
                    reason="Computer went to sleep, session ended automatically.",
                )
                return

            last_tick = now
            ticks += 1
            if ticks % HEARTBEAT_EVERY == 0:
                state["last_heartbeat"] = now
                save_state(state)

            print(
                f"\r {fmt(int(now - state['started_at']))}  (Ctrl+C to finish)",
                end="",
                flush=True,
            )
    except KeyboardInterrupt:
        print()
        finish_session(client, state, end_ts=time.time())


@click.group()
@click.pass_context
def session(ctx):
    """Manage study sessions."""
    ctx.obj = CosmosClient(BASE_URL, get_access_token())


@session.command(name="start")
@click.argument("title", required=False)
@click.option("--description", "-d", default="", help="Session description")
@click.pass_obj
def start_session(client, title, description=""):
    if load_state():
        ui.warning("A session is already active. Run `session complete` first.")
        return

    courses = client.get_courses()
    if not courses:
        ui.warning("You have no active course.")
        return

    if title is None:
        course_id = questionary.select(
            "Pick a course to start the session",
            choices=ui.build_course_choices(courses),
            style=ui.cosmos_qmark_style,
        ).ask()
        if course_id is None:
            ui.cancelled()
            return
        selected = next(c for c in courses if c["_id"] == course_id)
    else:
        selected = next((c for c in courses if c["title"] == title), None)
        if selected is None:
            ui.error(f"No course found with title '{title}'.")
            return
        course_id = selected["_id"]

    if not description:
        description = questionary.text(
            "What will you work on? (optional description)",
            style=ui.cosmos_qmark_style,
        ).ask()
        if description is None:
            ui.cancelled()
            return

    try:
        result = client.start_session(course_id, description)
    except Exception as e:
        ui.error(f"Failed to start session: {e}")
        return

    started = time.time()
    state = {
        "course_id": course_id,
        "session_id": result["session"]["_id"],
        "course_title": selected["title"],
        "started_at": started,
        "last_heartbeat": started,
    }
    save_state(state)

    ui.success(
        f"Session started for [bold]'{selected['title']}'[/bold] "
        f"at {datetime.fromtimestamp(started):%H:%M}"
    )
    run_timer(client, state)


@session.command(name="complete")
@click.pass_obj
def complete_session(client):
    """Complete the active session (fallback if the timer isn't running)."""
    state = load_state()
    if not state:
        ui.warning("No active session.")
        return

    now = time.time()
    if now - state["last_heartbeat"] > 15:
        # Timer process is gone (closed terminal, crash, sleep): end at last heartbeat
        finish_session(
            client,
            state,
            end_ts=state["last_heartbeat"],
            reason="Timer was not running, using last known activity time.",
        )
    else:
        finish_session(client, state, end_ts=now)
        
        

@session.command(name="progress")
@click.argument("title", required=False)
@click.option(
    "--week", "-w", default=0, type=int,
    help="Week offset: 0 = this week, -1 = last week, and so on",
)
@click.pass_obj
def progress(client, title, week):
    """Show weekly study time for a course."""
    courses = client.get_courses()
    if not courses:
        ui.warning("You have no active course.")
        return

    if title is None:
        course_id = questionary.select(
            "Pick a course",
            choices=ui.build_course_choices(courses),
            style=ui.cosmos_qmark_style,
        ).ask()
        if course_id is None:
            ui.cancelled()
            return
        selected = next(c for c in courses if c["_id"] == course_id)
    else:
        selected = next((c for c in courses if c["title"] == title), None)
        if selected is None:
            ui.error(f"No course found with title '{title}'.")
            return
        course_id = selected["_id"]

    try:
        data = client.get_weekly_progress(
            course_id, week=week, tz=get_localzone_name()
        )
    except Exception as e:
        ui.error(f"Failed to load progress: {e}")
        return

    ui.weekly_progress(data, color=selected.get("color", ui.DEFAULT_COLOR))
