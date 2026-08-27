import click
import questionary
from cosmos_cli.api import CosmosClient
from cosmos_cli.config import BASE_URL
from cosmos_cli.auth import get_access_token
from cosmos_cli import ui

token = get_access_token()
client = CosmosClient(BASE_URL, token)

@click.group()
def session():
    """Manage study sessions."""
    pass


@session.command(name="start")
@click.option("--description", default=None, help="Session description")
def start_session(description: str):
    courses = client.get_courses()

    if not courses:
        ui.warning("You have no active course.")
        return

    course_names = [c["title"] for c in courses]
    choice = questionary.select(
        "Which course?", choices=course_names, style=ui.cosmos_qmark_style
    ).ask()

    if choice is None:
        ui.cancelled()
        return

    selected_course = next(c for c in courses if c["title"] == choice)
    course_id = selected_course["_id"]

    client.start_session(course_id, description)
    ui.success(f"Session started for [bold]{selected_course['title']}[/bold]")