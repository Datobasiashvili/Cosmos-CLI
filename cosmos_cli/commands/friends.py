import click
from cosmos_cli.auth import get_access_token
from cosmos_cli.api import CosmosClient
from cosmos_cli.config import BASE_URL
from cosmos_cli.ui import friends_status_list
from cosmos_cli import ui


@click.group()
@click.pass_context
def friends(ctx):
    """Manage your cosmo friends"""
    token = get_access_token()
    ctx.obj = CosmosClient(BASE_URL, token)
    
    
@friends.command(name="ls")
@click.option("--online", is_flag=True, help="List online friends only")
@click.option("--offline", is_flag=True, help="List offline friends only")
@click.pass_obj
def list_friends(client, online: bool, offline: bool):
    """List your cosmo friends' statuses."""
    friends_statuses = client.get_friends_status()

    if online and offline:
        ui.error("Use either --online or --offline, not both.")
        return

    if online:
        filtered = [f for f in friends_statuses if f.get("online")]
        empty_message = "You have no online friends"
    elif offline:
        filtered = [f for f in friends_statuses if not f.get("online")]
        empty_message = "You have no offline friends"
    else:
        filtered = friends_statuses
        empty_message = "You have no friends. Add them using 'cosmos friends add'"
    if not filtered:
        ui.warning(empty_message)
        return


    friends_status_list(filtered)
    
    
        

