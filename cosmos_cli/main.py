import click
from cosmos_cli.ui import banner
from cosmos_cli.commands.sessions import session
from cosmos_cli.commands.courses import course
from cosmos_cli.auth import login
from cosmos_cli.commands.friends import friends

@click.group()
@click.pass_context
def cli(ctx):
    """Cosmos CLI."""
    if ctx.invoked_subcommand is None:
        banner()

cli.add_command(session)
cli.add_command(course)
cli.add_command(login)
cli.add_command(friends)