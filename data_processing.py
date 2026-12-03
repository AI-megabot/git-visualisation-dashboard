def process_github_commits(commits):
    processed_commits = []

    for commit in commits:
        processed_commits.append({
            "message": commit["commit"]["message"].split("\n")[0],
            "author": commit["commit"]["author"]["name"],
            "date": commit["commit"]["author"]["date"],
            "sha": commit["sha"]
        })

    return processed_commits

def process_gitlab_commits(commits):
    processed_commits = []

    for commit in commits:
        processed_commits.append({
            "message": commit["title"],
            "author": commit["author_name"],
            "date": commit["created_at"],
            "sha": commit["id"]
        })

    return processed_commits

def count_commits_by_date(commits):
    commit_counts = {}

    for commit in commits:
        date = commit["date"][:10]

        if date not in commit_counts:
            commit_counts[date] = 0

        commit_counts[date] += 1

    return dict(sorted(commit_counts.items()))

def count_commits_by_author_and_date(commits):
    contributor_activity = {}

    for commit in commits:
        author = commit["author"]
        date = commit["date"][:10]

        if author not in contributor_activity:
            contributor_activity[author] = {}

        if date not in contributor_activity[author]:
            contributor_activity[author][date] = 0

        contributor_activity[author][date] += 1

    return contributor_activity

def process_commit_churn(commit_details):
    return {
        "date": commit_details["commit"]["author"]["date"][:10],
        "additions": commit_details["stats"]["additions"],
        "deletions": commit_details["stats"]["deletions"]
    }

def count_churn_by_date(churn_records):
    daily_churn = {}

    for record in churn_records:
        date = record["date"]

        if date not in daily_churn:
            daily_churn[date] = {
                "additions": 0,
                "deletions": 0
            }

        daily_churn[date]["additions"] += record["additions"]
        daily_churn[date]["deletions"] += record["deletions"]

    return dict(sorted(daily_churn.items()))


