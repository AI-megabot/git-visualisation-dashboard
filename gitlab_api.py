import json
from urllib.parse import quote
from urllib.request import Request, urlopen

def get_repository(project_path):
    encoded_path = quote(project_path, safe="")
    url = f"https://gitlab.com/api/v4/projects/{encoded_path}"
    request = Request(url, headers={"User-Agent": "Git-Visualisation-Dashboard"})

    with urlopen(request, timeout=10) as response:
        return json.load(response)

def get_commits(project_path):
    encoded_path = quote(project_path, safe="")
    all_commits = []

    for page in range(1, 11):
        url = f"https://gitlab.com/api/v4/projects/{encoded_path}/repository/commits?per_page=50&page={page}"
        request = Request(url, headers={"User-Agent": "Git-Visualisation-Dashboard"})

        with urlopen(request, timeout=10) as response:
            commits = json.load(response)

        all_commits.extend(commits)

        if len(commits) < 50:
            break

    return all_commits

def get_branches(project_path):
    encoded_path = quote(project_path, safe="")
    url = f"https://gitlab.com/api/v4/projects/{encoded_path}/repository/branches?per_page=10"
    request = Request(url, headers={"User-Agent": "Git-Visualisation-Dashboard"})

    with urlopen(request, timeout=10) as response:
        return json.load(response)

def get_commit_details(project_path, sha):
    encoded_path = quote(project_path, safe="")
    url = f"https://gitlab.com/api/v4/projects/{encoded_path}/repository/commits/{sha}"
    request = Request(url, headers={"User-Agent": "Git-Visualisation-Dashboard"})

    with urlopen(request, timeout=10) as response:
        return json.load(response)
