import subprocess
import webbrowser
from config import CLIENT_ID, KEYCHAIN_SERVICE


def get_token():
    result = subprocess.run(
        [
            "security",
            "find-generic-password",
            "-a",
            "anilist",
            "-s",
            KEYCHAIN_SERVICE,
            "-w",
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError("Not logged in. Run 'anime login' first.")

    return result.stdout.strip()


def get_clipboard_token():
    result = subprocess.run(["pbpaste"], capture_output=True, text=True, check=True)
    return result.stdout.strip()


def login():
    url = (
        "https://anilist.co/api/v2/oauth/authorize"
        f"?client_id={CLIENT_ID}&response_type=token"
    )

    print(url)

    webbrowser.open(url)

    input("Copy token then presss enter...")

    token = get_clipboard_token()

    print("Token Received", flush=True)

    if not token:
        print("Login cancelled.")
        return

    print("Starting Keychain service", flush=True)

    subprocess.run(
        [
            "security",
            "add-generic-password",
            "-U",
            "-a",
            "anilist",
            "-s",
            KEYCHAIN_SERVICE,
            "-w",
            token,
        ],
        check=True,
        timeout=10,
    )

    print("Token saved to MacOS Keychain")
