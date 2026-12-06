import click
import questionary
from cosmos_cli.constants.color_options import COURSE_COLOR_OPTIONS
from cosmos_cli.config import BASE_URL
from cosmos_cli.auth import get_access_token
from cosmos_cli.api import CosmosClient
from cosmos_cli import ui


@click.group()
@click.pass_context
def course(ctx):
    """Manage cosmo courses."""
    token = get_access_token()
    ctx.obj = CosmosClient(BASE_URL, token)


@course.command(name="add")
@click.argument("title", required=False)
@click.option("--color", default=None, help="Hex color for the course")
@click.pass_obj
def add_course(client, title: str, color: str):
    """Add a new course."""
    if title is None:
        title = questionary.text(
            "Choose a title for your new course (max length 100):",
            style=ui.cosmos_qmark_style,
        ).ask()
        if title is None:
            ui.cancelled()
            return

    if color is None:
        color = questionary.select(
            "Pick a color for this course:",
            choices=ui.build_color_choices(COURSE_COLOR_OPTIONS),
            style=ui.cosmos_qmark_style,
        ).ask()

        if color is None:
            ui.cancelled()
            return

    try:
        result = client.add_course(title, color)
    except Exception as e:
        ui.error(f"Failed to create course: {e}")
        return

    ui.success(f"Created course: [bold]{result['course']['title']}[/bold]")


@course.command()
@click.argument("title", required=False)
@click.pass_obj
def archive(client, title: str):
    """Archive a course"""
    courses = client.get_courses()

    if not courses:
        ui.warning("You have no courses to archive.")
        return

    if title is None:
        course_id = questionary.select(
            "Pick a course to archive:",
            choices=ui.build_course_choices(courses),
            style=ui.cosmos_qmark_style,
        ).ask()

        if course_id is None:
            ui.cancelled()
            return
    else:
        selected = next((c for c in courses if c["title"] == title), None)
        if selected is None:
            ui.error(f"No course found with title '{title}'.")
            return
        course_id = selected["_id"]

    try:
        result = client.archive_course(course_id)
    except Exception as e:
        ui.error(f"Failed to archive course: {e}")
        return

    ui.success(f"Course archived successfully")


@course.command(name="ls")
@click.option("--archived", is_flag=True, help="Show archived courses only.")
@click.pass_obj
def list_courses(client, archived: bool):
    """List your cosmo courses."""
    if archived:
        courses = client.get_archived_courses()
        empty_message = "You have no archived courses."
    else:
        courses = client.get_courses()
        empty_message = "You have no courses yet. Add one with `cosmos course add`."
    if not courses:
        ui.warning(empty_message)
        return

    ui.courses_table(courses, archived=archived)


@course.command(name="delete")
@click.argument("title", required=False)
@click.pass_obj
def delete_course(client, title):
    """Delete cosmo course"""
    courses = client.get_courses() + client.get_archived_courses()

    if title == None:
        course_id = questionary.select(
            "Pick a course to delete",
            choices=ui.build_course_choices(courses),
            style=ui.cosmos_qmark_style,
        ).ask()

        if course_id is None:
            ui.cancelled()
            return

        selected = next(c for c in courses if c["_id"] == course_id)
        confirm = questionary.confirm(
            f"Are you sure you want to delete '{selected['title']}'? This cannot be undone."
        ).ask()

        if not confirm:
            ui.cancelled()
            return
    else:
        selected = next((c for c in courses if c["title"] == title), None)
        if selected is None:
            ui.error(f"No course found with title '{title}'.")
            return
        course_id = selected["_id"]

        confirm = questionary.confirm(
            f"Are you sure you want to delete '{selected['title']}'? This cannot be undone."
        ).ask()

        if not confirm:
            ui.cancelled()
            return

    try:
        result = client.delete_course(course_id)
    except Exception as e:
        ui.error(f"Failed to delete course: {e}")
        return

    ui.success(f"Course deleted successfully")


# reactivate archived courses
