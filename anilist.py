import requests
from config import DB_API_URL
from auth import get_token


def graphql(query, variables=None, token=None):
    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.post(
        DB_API_URL,
        json={"query": query, "variables": variables or {}},
        headers=headers,
        timeout=15,
    )

    try:
        result = response.json()
    except ValueError:
        response.raise_for_status()
        raise RuntimeError("AniList returned invalid JSON")

    if "errors" in result:
        for error in result["errors"]:
            print("AniList error:", error.get("message"))
            if "validation" in error:
                print("Validation:", error["validation"])

    response.raise_for_status()

    if "errors" in result:
        raise RuntimeError("AniList GraphQL request failed")

    return result["data"]


def get_user():
    query = """
    query {
        Viewer {
            id
            name
        }
    }
    """
    data = graphql(query, token=get_token())
    return data["Viewer"]


def search_anime(title):
    query = """
    query ($search: String) {
        Page(perPage: 10) {
            media(search: $search, type: ANIME) {
                id
                title {
                    romaji
                    english
                }
                episodes
                isFavourite
            }
        }
    }
    """

    data = graphql(query, {"search": title}, token=get_token())
    return data["Page"]["media"]


def get_watchlist(username, status="CURRENT"):
    query = """
    query ($username: String, $status: MediaListStatus) {
        MediaListCollection(
            userName: $username
            type: ANIME
            status: $status
        ) {
            lists {
                entries {
                    id
                    status
                    progress 
                    media {
                        id
                        title {
                            romaji
                        }
                        episodes
                        isFavourite
                    }
                }
            }
        }
    }
    """

    data = graphql(query, {"username": username, "status": status}, token=get_token())
    lists = data["MediaListCollection"]["lists"] or []

    return [entry for group in lists for entry in group["entries"]]


def get_progress(anime_id):
    query = """
    query ($id: Int) {
        Media(id: $id, type: ANIME) {
            id
            title {
                romaji
            }
            episodes
            mediaListEntry {
                id
                progress
                status
            }
        }
    }
    """
    data = graphql(query, {"id": anime_id}, token=get_token())

    anime = data["Media"]

    if anime is None:
        return None

    entry = anime["mediaListEntry"]

    return {
        "anime_id": anime["id"],
        "title": anime["title"]["romaji"],
        "entry_id": entry["id"] if entry else None,
        "progress": entry["progress"] if entry else 0,
        "episodes": anime["episodes"],
    }


def update_progress(anime_id, episode, entryId=None):
    mutation = """
    mutation(
        $id: Int,
        $mediaId: Int,
        $progress: Int,
        $status: MediaListStatus
    ) {
        SaveMediaListEntry(
            id: $id,
            mediaId: $mediaId,
            progress: $progress,
            status: $status
        ) {
            id
            progress
            status
        }
    }
    """

    variables = {
        "id": entryId,
        "mediaId": anime_id,
        "progress": episode,
        "status": "CURRENT" if entryId is None else None,
    }

    return graphql(mutation, variables, token=get_token())["SaveMediaListEntry"]


def favourite_anime(anime_id):
    mutation = """
    mutation($animeId: Int) {
        ToggleFavourite(animeId: $animeId) {
            anime {
                nodes {
                    id
                }
            }
        }
        }"""

    return graphql(mutation, {"animeId": anime_id}, token=get_token())[
        "ToggleFavourite"
    ]


def user(username):
    query = """
    query($username: String) {
     User(
         name: $username
     )   {
            id
            name
            avatar {
                medium
            }
            siteUrl
        }
    }
    """
    data = graphql(query, {"username": username})
    return data["User"]
