import requests
import time
import os
import json


_oauth_token = None
_github_token = None

AUTH_URL = "https://api.github.com/copilot_internal/v2/token"


def authorize():
    global _oauth_token, _github_token
    _oauth_token = get_token()

    if _github_token and _github_token["expires_at"] > time.time():
        return _github_token.get("token")

    headers = {"Authorization": f"Bearer {_oauth_token}", "Accept": "application/json"}
    print(AUTH_URL, headers)
    response = requests.get(AUTH_URL, headers=headers)

    if response.status_code != 200:
        return None

    _github_token = response.json()
    return _github_token.get("token")


_oauth_token = None


def find_config_path():
    path = os.path.expandvars("$XDG_CONFIG_HOME")

    if os.path.isdir(path):
        return path
    elif os.name == "nt":
        path = os.path.expanduser("~/AppData/Local")
        if os.path.isdir(path):
            return path
    else:
        path = os.path.expanduser("~/.config")
        if os.path.isdir(path):
            return path
    return None


def get_token():
    global _oauth_token
    if _oauth_token:
        return _oauth_token

    token = os.getenv("GITHUB_TOKEN")
    codespaces = os.getenv("CODESPACES")
    if token and codespaces:
        return token

    config_path = find_config_path()
    if not config_path:
        return None

    file_paths = [
        os.path.join(config_path, "github-copilot", "hosts.json"),
        os.path.join(config_path, "github-copilot", "apps.json"),
    ]

    for file_path in file_paths:
        if os.path.exists(file_path):
            with open(file_path, "r") as file:
                userdata = json.load(file)
                for key, value in userdata.items():
                    if "github.com" in key:
                        return value.get("oauth_token")
    return None


if __name__ == "__main__":
    token = get_token()
    api_key = authorize()
