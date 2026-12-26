import requests

BASE_URL = "https://api.github.com"


def get_user(username):
    url = f"{BASE_URL}/users/{username}"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()


def get_repos(username):
    repos = []
    page = 1

    while True:
        url = f"{BASE_URL}/users/{username}/repos"

        response = requests.get(
            url,
            params={"per_page": 100, "page": page},
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        repos.extend(data)

        if len(data) < 100:
            break

        page += 1

    return repos