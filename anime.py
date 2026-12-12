import argparse
from display import display_avatar
from config import YELLOW, RESET, STAR
from auth import login
import anilist


def main():
    parser = argparse.ArgumentParser(description="AniList CLI")

    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("login")
    commands.add_parser("whoami")

    user = commands.add_parser("user")
    user.add_argument("username")

    search = commands.add_parser("search")
    search.add_argument("title")

    watchlist = commands.add_parser("list")
    watchlist.add_argument(
        "username",
        nargs="?",
        default=None,
        help="Anilist username.(Defaults to logged-in user)",
    )

    status = watchlist.add_mutually_exclusive_group()

    status.add_argument(
        "-c", "--completed", action="store_true", help="Show completed anime"
    )

    status.add_argument(
        "-p", "--planning", action="store_true", help="Show planned anime"
    )

    status.add_argument(
        "-d", "--dropped", action="store_true", help="Show dropped anime"
    )

    status.add_argument("-a", "--all", action="store_true", help="Show all anime")

    args = parser.parse_args()

    if args.command == "search":
        results = anilist.search_anime(args.title)
        browse_anime(results)

    elif args.command == "list":

        username = args.username

        if username is None:
            username = anilist.get_user()["name"]

        status = "CURRENT"

        if args.completed:
            status = "COMPLETED"
        elif args.planning:
            status = "PLANNING"
        elif args.dropped:
            status = "DROPPED"
        elif args.all:
            status = None

        entries = anilist.get_watchlist(username, status)

        if not entries:
            print(f"No animes found for {username}.")
            return

        anime_list = [
            {
                **entry["media"],
                "entry_id": entry["id"],
                "progress": entry["progress"],
                "status": entry["status"],
            }
            for entry in entries
        ]

        browse_anime(anime_list)

    elif args.command == "login":
        login()
    elif args.command == "whoami":
        user = anilist.get_user()
        print(f'Logged in as : {user["name"]}')
    elif args.command == "user":
        user = anilist.user(args.username)

        if user is None:
            print("User not found.")
            return

        print(f"\nUsername: {user["name"]}")
        avatar = user["avatar"]["medium"]

        if avatar:
            display_avatar(avatar)
        print(f"User ID: {user["id"]}")
        print(f"Profile: {user["siteUrl"]}")


def select_anime(anime_list):
    if not anime_list:
        print("No anime found")
        return None

    for i, anime in enumerate(anime_list, start=1):
        title = anime["title"]["romaji"]
        favorite = anime.get("isFavourite")

        if favorite:
            print(f"{YELLOW}{i}.\t{STAR}{title}{RESET}")
        else:
            print(f"{i}.\t {title}")

    print("0.\t Quit")

    while True:
        choice = input("\nSelect Anime: ").strip()

        if not choice.isdigit():
            print("Please select a number.")
            continue

        choice = int(choice)

        if choice == 0:
            return None

        if 1 <= choice <= len(anime_list):
            return anime_list[choice - 1]

        print("Invalid selection.")


def browse_anime(anime_list):
    while True:
        selected = select_anime(anime_list)

        if selected is None:
            return

        interact(selected)


def interact(anime):
    while True:
        title = anime["title"]["romaji"]
        favourite = anime.get("isFavourite", False)
        if favourite:
            print(f"\n{YELLOW}{STAR*5}{title}{STAR*5}{RESET}")
        else:
            print(f"\n{"-"*5}{title}{"-"*5}")

        print("1. Next episode")
        print("2. Set episode progress")
        print("3. Toggle favourite")
        print("0. Back")

        choice = input("\n Action: ").strip()

        match choice:
            case "1":
                next_episode(anime["id"])
            case "2":
                set_episode_progress(anime["id"])
            case "3":
                favorite = anime.get("isFavourite", False)
                anilist.favourite_anime(anime["id"])
                anime["isFavourite"] = not favorite
                if anime["isFavourite"]:
                    print("★ Added to favorites!")
                else:
                    print("☆ Removed from favorites!")
            case "0":
                return
            case _:
                print("invalid action.")


def next_episode(anime_id):
    anime = anilist.get_progress(anime_id)

    if anime is None:
        print("Anime not found")
        return

    progress = anime["progress"]
    total = anime["episodes"]

    next_progress = progress + 1

    if total is not None and progress >= total:
        print("You've already watched all episodes")
        return

    print(f"\n{anime['title']}")
    print(f"Progress: {progress} => {next_progress}")

    confirm = input("Save to Anilist? Y/N: ").strip().lower()

    if confirm != "y":
        print("Cancelled")
        return

    updated = anilist.update_progress(
        anime_id, next_progress, entryId=anime["entry_id"]
    )

    print(f"Progress updated to {updated['progress']}")


def set_episode_progress(anime_id):
    anime = anilist.get_progress(anime_id)

    if anime is None:
        print("Anime not found")
        return

    total = anime["episodes"]

    try:
        new_progress = int(input(f"\nEnter new progress (0-{total or '?'}): "))
    except ValueError:
        print("Enter a valid number")
        return

    if new_progress < 0:
        print("Progress can't be negative")
        return

    if total is not None and new_progress > total:
        print("Cant set progress above total episodes")
        return

    updated = anilist.update_progress(
        anime_id, episode=new_progress, entryId=anime["entry_id"]
    )

    print(f"Progress updated to {updated['progress']}")


if __name__ == "__main__":
    main()
