import requests
import time
import os
import json


class CopilotAuth:
    """
    GitHub Copilot authentication manager.
    Handles OAuth token retrieval and GitHub Copilot API token management.
    """

    AUTH_URL = "https://api.github.com/copilot_internal/v2/token"

    def __init__(self):
        """Initialize the CopilotAuth instance."""
        self._oauth_token = None
        self._github_token = None

    def authorize(self):
        """
        Obtain a valid GitHub Copilot API token.

        Returns:
            str: The GitHub Copilot API token or None if authentication fails.
        """
        if not self._oauth_token:
            self._oauth_token = self.get_token()

        if not self._oauth_token:
            return None

        # Check if we have a valid cached token
        if self._github_token and self._github_token.get("expires_at", 0) > time.time():
            return self._github_token.get("token")

        try:
            headers = {
                "Authorization": f"Bearer {self._oauth_token}",
                "Accept": "application/json",
            }
            print(self.AUTH_URL, headers)
            response = requests.get(self.AUTH_URL, headers=headers)

            if response.status_code != 200:
                print(f"Authentication failed with status code: {response.status_code}")
                return None

            self._github_token = response.json()
            return self._github_token.get("token")
        except requests.RequestException as e:
            print(f"Error during authentication request: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error during authentication: {e}")
            return None

    def find_config_path(self):
        """
        Find the appropriate configuration directory.

        Returns:
            str: Path to the configuration directory or None if not found.
        """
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

    def get_token(self):
        """
        Get the GitHub OAuth token from environment or config files.

        Returns:
            str: GitHub OAuth token or None if not found.
        """
        if self._oauth_token:
            return self._oauth_token

        # Check environment variables first
        token = os.getenv("GITHUB_TOKEN")
        codespaces = os.getenv("CODESPACES")
        if token and codespaces:
            return token

        # Then check config files
        config_path = self.find_config_path()
        if not config_path:
            return None

        file_paths = [
            os.path.join(config_path, "github-copilot", "hosts.json"),
            os.path.join(config_path, "github-copilot", "apps.json"),
        ]

        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    with open(file_path, "r") as file:
                        userdata = json.load(file)
                        for key, value in userdata.items():
                            if "github.com" in key and isinstance(value, dict):
                                return value.get("oauth_token")
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error reading config file {file_path}: {e}")

        return None


# Create a global instance for backward compatibility
_auth_instance = CopilotAuth()


# Maintain original function interfaces for backward compatibility
def authorize():
    """Backward-compatible function to get a GitHub Copilot API token."""
    return _auth_instance.authorize()


def find_config_path():
    """Backward-compatible function to find the config path."""
    return _auth_instance.find_config_path()


def get_token():
    """Backward-compatible function to get the GitHub OAuth token."""
    return _auth_instance.get_token()


if __name__ == "__main__":
    token = get_token()
    api_key = authorize()
