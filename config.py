import os
from dotenv import load_dotenv

load_dotenv()

# AniList configuration
DB_API_URL = os.getenv(
    "DB_API_URL",
    "https://graphql.anilist.co"
)

CLIENT_ID = os.getenv("CLIENT_ID")

KEYCHAIN_SERVICE = "anime-cli-anilist"

# Terminal formatting
YELLOW = "\033[33m"
RESET = "\033[0m"
STAR = "★"