def total_stars(repos):
    return sum(repo["stargazers_count"] for repo in repos)


def total_forks(repos):
    return sum(repo["forks_count"] for repo in repos)


def language_distribution(repos):
    languages = {}

    for repo in repos:
        language = repo["language"]

        if language:
            languages[language] = languages.get(language, 0) + 1

    return languages


def top_repos(repos):
    return sorted(
        repos,
        key=lambda repo: repo["stargazers_count"],
        reverse=True
    )[:5]


def recent_repos(repos):
    return sorted(
        repos,
        key=lambda repo: repo["updated_at"],
        reverse=True
    )[:5]