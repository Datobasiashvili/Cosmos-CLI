import json
import time
from pathlib import Path

import click
import requests
import webbrowser

from cosmos_cli.config import AUTH0_DOMAIN, AUTH0_CLIENT_ID, AUTH0_AUDIENCE
from cosmos_cli import ui

TOKEN_PATH = Path.home() / ".cosmos" / "auth.json"


def _save_tokens(tokens: dict):
    TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_PATH.write_text(json.dumps({
        "access_token": tokens["access_token"],
        "refresh_token": tokens.get("refresh_token"),
        "id_token": tokens.get("id_token"),
    }))
    TOKEN_PATH.chmod(0o600)


def _load_tokens() -> dict | None:
    if not TOKEN_PATH.exists():
        return None
    return json.loads(TOKEN_PATH.read_text())


def get_access_token() -> str | None:
    tokens = _load_tokens()
    return tokens.get("access_token") if tokens else None


def get_refresh_token() -> str | None:
    tokens = _load_tokens()
    return tokens.get("refresh_token") if tokens else None


def refresh_access_token() -> str | None:
    """Use the stored refresh token to get a new access token, save it, and return it.
    Returns None if there's no refresh token or the refresh fails (e.g. user needs to re-login).
    """
    refresh_token = get_refresh_token()
    if not refresh_token:
        return None

    response = requests.post(
        f"https://{AUTH0_DOMAIN}/oauth/token",
        data={
            "grant_type": "refresh_token",
            "client_id": AUTH0_CLIENT_ID,
            "refresh_token": refresh_token,
        },
    )

    if response.status_code != 200:
        return None

    tokens = response.json()
    tokens.setdefault("refresh_token", refresh_token)
    _save_tokens(tokens)
    return tokens["access_token"]


def logout():
    if TOKEN_PATH.exists():
        TOKEN_PATH.unlink()


@click.command(name="login")
def login():
    """Log in to your account"""
    device_response = requests.post(
        f"https://{AUTH0_DOMAIN}/oauth/device/code",
        data={
            "client_id": AUTH0_CLIENT_ID,
            "scope": "openid profile email offline_access",
            "audience": AUTH0_AUDIENCE,
            "prompt": "login",
        },
    )
    device_response.raise_for_status()
    device_data = device_response.json()

    ui.info(f"Go to: {device_data['verification_uri_complete']}")
    ui.info(f"Enter code: {device_data['user_code']}")
    webbrowser.open(device_data["verification_uri_complete"])

    interval = device_data.get("interval", 5)
    expires_in = device_data["expires_in"]
    elapsed = 0

    while elapsed < expires_in:
        time.sleep(interval)
        elapsed += interval

        token_response = requests.post(
            f"https://{AUTH0_DOMAIN}/oauth/token",
            data={
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                "device_code": device_data["device_code"],
                "client_id": AUTH0_CLIENT_ID,
                "audience": AUTH0_AUDIENCE,
            },
        )
        tokens = token_response.json()

        if token_response.status_code == 200:
            _save_tokens(tokens)
            ui.success("Logged in successfully!")
            return

        error = tokens.get("error")
        if error == "authorization_pending":
            continue
        elif error == "slow_down":
            interval += 5
            continue
        else:
            ui.error(f"Login failed: {error}")
            return

    ui.error("Login timed out.")