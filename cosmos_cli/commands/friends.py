import click
from cosmos_cli.auth import get_access_token
from cosmos_cli.api import CosmosClient
from cosmos_cli.config import BASE_URL

token = get_access_token()
client = CosmosClient(BASE_URL, token)

@click.group()
def friends():
    """Manage your cosmo friends"""
    
@friends.command(name="ls")
def list_friends():
    friends = client.get_friends()
    print(friends)