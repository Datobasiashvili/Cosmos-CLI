from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.theme import Theme
import questionary
from questionary import Choice
from helpers.fmt import fmt, fmt_minutes
from rich.markup import escape
from datetime import datetime


BAR_WIDTH = 30
BLOCK = "█"
DEFAULT_COLOR = "#7c6fff"

cosmos_theme = Theme({
    "brand": "bold magenta",
    "success": "bold green",
    "error": "bold red",
    "warning": "bold yellow",
    "info": "cyan",
    "muted": "dim white",
})

console = Console(theme=cosmos_theme)

BRAND_PREFIX = "[brand]✦ cosmos[/brand]"


def banner():
    """Show this once, e.g. on `cosmos --help` or first run of any group."""
    console.print(
        Panel.fit(
            "[bold magenta]COSMOS CLI[/bold magenta]\n[muted]manage your courses & sessions[/muted]",
            border_style="magenta",
        )
    )


def success(msg: str):
    console.print(f"{BRAND_PREFIX} [success]✔[/success] {msg}")


def error(msg: str):
    console.print(f"{BRAND_PREFIX} [error]✘[/error] {msg}")


def info(msg: str):
    console.print(f"{BRAND_PREFIX} [info]›[/info] {msg}")


def warning(msg: str):
    console.print(f"{BRAND_PREFIX} [warning]⚠[/warning] {msg}")


def cancelled():
    console.print(f"{BRAND_PREFIX} [muted]cancelled.[/muted]")


def courses_table(courses: list[dict], archived: bool = False):
    title = "Archived Courses" if archived else "Your Courses"
    console.rule(f"[bold magenta]{title}[/bold magenta]", style="magenta")
    
    if archived:
        table = Table(border_style="violet", header_style="bold violet", )
    else:
        table = Table(border_style="magenta", header_style="bold magenta")
    
    table.add_column("Course")
    table.add_column("Color")
    table.add_column("ID", style="muted")
    for c in courses:
        hex_color = c.get("color", "")
        swatch = f"[{hex_color}]●[/{hex_color}] {hex_color}" if hex_color else "-"
        table.add_row(c["title"], swatch, c["_id"])
    console.print(table)


cosmos_qmark_style = questionary.Style([
    ("qmark", "fg:#d33bff bold"),      
    ("question", "bold"),
    ("answer", "fg:#00c2c2 bold"),
    ("pointer", "fg:#d33bff bold"),
    ("highlighted", "fg:#d33bff bold"),
    ("selected", "fg:#00c2c2"),
])

def build_color_choices(color_options: list[dict]) -> list[Choice]:
    """
    Turns [{"label": "Red", "hex": "#ff0000"}, ...] into questionary
    Choices that render an actual colored swatch next to the label.
    """
    choices = []
    for opt in color_options:
        hex_color = opt["hex"]
        label = opt["label"]
        choices.append(
            Choice(
                title=[
                    (f"fg:{hex_color} bold", "● "),  
                    ("", label),                      
                ],
                value=hex_color,
            )
        )
    return choices

def build_course_choices(courses: list[dict]) -> list[Choice]:
    """
    Turns course dicts into questionary Choices, showing each course's
    color swatch next to its title. Returns the course's _id as the value.
    """
    choices = []
    for c in courses:
        hex_color = c.get("color", "#ffffff")
        choices.append(
            Choice(
                title=[
                    (f"fg:{hex_color} bold", "● "),
                    ("", c["title"]),
                ],
                value=c["_id"],
            )
        )
    return choices

def friends_status_list(friends: list[dict]):
    console.rule("[bold magenta]Cosmo Friends[/bold magenta]", style="magenta")

    if not friends:
        console.print("[muted]No friends yet.[/muted]")
        return

    studying = [f for f in friends if f.get("online") and f.get("studying")]
    online_idle = [f for f in friends if f.get("online") and not f.get("studying")]
    offline = [f for f in friends if not f.get("online")]

    if studying:
        console.print("[bold cyan]◈ Studying Now[/bold cyan]")
        for f in studying:
            title = f.get("studying") or "a session"
            time = f.get("studyingFor")
            hex_color = f.get("color") or "#00c2c2"
            time_str = f" [muted]· {time}[/muted]" if time else ""
            console.print(
                f"  [success]●[/success] [bold]{f['username']}[/bold] "
                f"[muted]→[/muted] [{hex_color}]{title}[/{hex_color}]{time_str}"
            )
        console.print()

    if online_idle:
        console.print("[bold green]● Online[/bold green]")
        for f in online_idle:
            console.print(f"  [success]●[/success] [bold]{f['username']}[/bold]")
        console.print()

    if offline:
        console.print("[muted]○ Offline[/muted]")
        for f in offline:
            offline_for = f.get("offlineFor") or "a while"
            console.print(f"  [muted]○ {f['username']}[/muted] [dim]offline {offline_for}[/dim]")




def weekly_progress(data: dict, color: str = DEFAULT_COLOR):
    days = data["days"]
    peak = max((d["minutes"] for d in days), default=0) or 1
    today = datetime.now().strftime("%Y-%m-%d")

    console.rule(f"[bold magenta]{escape(data['course']['title'])}[/bold magenta]", style="magenta")
    console.print(f"[muted]{data['weekStart']} → {data['weekEnd']}[/muted]\n")

    for d in days:
        is_today = d["date"] == today
        bar = BLOCK * round(d["minutes"] / peak * BAR_WIDTH)
        padding = " " * (BAR_WIDTH - len(bar))  # padded outside the markup so columns stay aligned

        marker = "[warning]▸[/warning]" if is_today else " "
        label = f"[warning]{d['day']}[/warning]" if is_today else f"[muted]{d['day']}[/muted]"
        minutes = fmt_minutes(d["minutes"])
        minutes = f"[bold]{minutes}[/bold]" if is_today else minutes

        console.print(f"{marker} {label}  [{color}]{bar}[/]{padding}  {minutes}")

    total = data["totalMinutes"]
    console.print(
        f"\n[info]Total[/info] {fmt_minutes(total)}   "
        f"[info]Avg/day[/info] {fmt_minutes(total // 7)}\n"
    )