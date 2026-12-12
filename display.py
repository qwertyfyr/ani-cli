import shutil
import subprocess

import requests


def display_avatar(url):
    if shutil.which("chafa") is None:
        print("Chafa is not installed, skipping avatar.")
        return
    response = requests.get(url, timeout=15)
    response.raise_for_status()

    subprocess.run(
        ["chafa", "--format", "symbols", "--colors", "full", "--size", "30x15", "-"],
        input=response.content,
        check=True,
    )
