from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.theme import Theme
import questionary
from questionary import Choice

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


# --- Shared questionary style so prompts match the theme too ----------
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