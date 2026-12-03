import json
import os
from urllib.request import Request, urlopen

def create_github_request(url):
    headers = {"User-Agent": "Git-Visualisation-Dashboard"}

    token = os.environ.get("GITHUB_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return Request(url, headers=headers)

def get_repository(owner, name):
    url = f"https://api.github.com/repos/{owner}/{name}"
    request = create_github_request(url)

    with urlopen(request, timeout=10) as response:
        return json.load(response)

def get_commits(owner, name):
    all_commits = []

    for page in range(1, 11):
        url = f"https://api.github.com/repos/{owner}/{name}/commits?per_page=50&page={page}"
        request = create_github_request(url)

        with urlopen(request, timeout=10) as response:
            commits = json.load(response)

        all_commits.extend(commits)

        if len(commits) < 50:
            break

    return all_commits

def get_branches(owner, name):
    url = f"https://api.github.com/repos/{owner}/{name}/branches?per_page=10"
    request = create_github_request(url)

    with urlopen(request, timeout=10) as response:
        return json.load(response)

def get_commit_details(owner, name, sha):
    url = f"https://api.github.com/repos/{owner}/{name}/commits/{sha}"
    request = create_github_request(url)

    with urlopen(request, timeout=10) as response:
        return json.load(response)
