import json
import os
import sys
from pathlib import Path

import msal
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["Mail.Read", "Mail.ReadWrite", "User.Read"]
CACHE_PATH = Path.home() / ".outlook_checker_cache.json"


def _get_app_config():
    client_id = os.environ.get("OUTLOOK_CLIENT_ID")
    tenant_id = os.environ.get("OUTLOOK_TENANT_ID", "common")
    if not client_id:
        print("Error: OUTLOOK_CLIENT_ID not set. Copy .env.example to .env and fill in your Azure app credentials.")
        sys.exit(1)
    return client_id, f"https://login.microsoftonline.com/{tenant_id}"


def _load_cache():
    cache = msal.SerializableTokenCache()
    if CACHE_PATH.exists():
        cache.deserialize(CACHE_PATH.read_text())
    return cache


def _save_cache(cache):
    if cache.has_state_changed:
        CACHE_PATH.write_text(cache.serialize())
        CACHE_PATH.chmod(0o600)


def _build_app(cache=None):
    client_id, authority = _get_app_config()
    return msal.PublicClientApplication(client_id, authority=authority, token_cache=cache)


def get_access_token():
    cache = _load_cache()
    app = _build_app(cache)

    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
        if result and "access_token" in result:
            _save_cache(cache)
            return result["access_token"]

    flow = app.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        print(f"Authentication error: {flow.get('error_description', 'Unknown error')}")
        sys.exit(1)

    print(f"\nTo sign in, visit: {flow['verification_uri']}")
    print(f"Enter code: {flow['user_code']}\n")

    result = app.acquire_token_by_device_flow(flow)
    if "access_token" not in result:
        print(f"Authentication failed: {result.get('error_description', 'Unknown error')}")
        sys.exit(1)

    _save_cache(cache)
    return result["access_token"]


def force_auth():
    if CACHE_PATH.exists():
        CACHE_PATH.unlink()
    return get_access_token()
