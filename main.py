from github_api import get_repository, get_commits, get_branches
from gitlab_api import get_repository as get_gitlab_repository, get_commits as get_gitlab_commits
from gitlab_api import get_branches as get_gitlab_branches
from data_processing import process_github_commits, process_gitlab_commits, count_commits_by_date
from visualisations import plot_commit_activity
from data_processing import count_commits_by_author_and_date
from visualisations import plot_contributor_heatmap
from github_api import get_commit_details
from data_processing import process_commit_churn
from data_processing import count_churn_by_date
from visualisations import plot_commit_churn

def main():
    repository = get_repository("python", "cpython")
    commits = get_commits("python", "cpython")
    processed_commits = process_github_commits(commits)

    churn_records = []

    for commit in processed_commits[::20][:5]:
        commit_details = get_commit_details("python", "cpython", commit["sha"])
        churn_data = process_commit_churn(commit_details)
        churn_records.append(churn_data)

    daily_churn = count_churn_by_date(churn_records)
    plot_commit_churn(daily_churn)

    print("\nGitHub daily commit churn:")

    for date, statistics in daily_churn.items():
        print("Date:", date)
        print("Lines added:", statistics["additions"])
        print("Lines deleted:", statistics["deletions"])
        print()

    contributor_activity = count_commits_by_author_and_date(processed_commits)
    commit_activity = count_commits_by_date(processed_commits)
    branches = get_branches("python", "cpython")

    print("Repository:", repository["full_name"])
    print("Default branch:", repository["default_branch"])

    print("\nRecent commits:")

    for commit in processed_commits[::20][:5]:
        print("Message:", commit["message"])
        print("Author:", commit["author"])
        print("Date:", commit["date"])
        print()

    print("\nRepository branches:")

    for branch in branches:
        print("Branch:", branch["name"])
        print("Latest commit SHA:", branch["commit"]["sha"])
        print()

    print("\nGitLab repository:")

    gitlab_repository = get_gitlab_repository("gitlab-org/gitlab-runner")

    print("Repository:", gitlab_repository["path_with_namespace"])
    print("Description:", gitlab_repository["description"])
    print("Default branch:", gitlab_repository["default_branch"])

    gitlab_commits = get_gitlab_commits("gitlab-org/gitlab-runner")
    processed_gitlab_commits = process_gitlab_commits(gitlab_commits)

    print("\nRecent GitLab commits:")

    for commit in processed_gitlab_commits:
        print("Message:", commit["message"])
        print("Author:", commit["author"])
        print("Date:", commit["date"])
        print()

    gitlab_branches = get_gitlab_branches("gitlab-org/gitlab-runner")

    print("\nGitLab repository branches:")

    for branch in gitlab_branches:
        print("Branch:", branch["name"])
        print("Latest commit SHA:", branch["commit"]["id"])
        print()

    print("\nGitHub commit activity by date:")

    for date, count in commit_activity.items():
        print(date, "-", count, "commits")

    plot_commit_activity(commit_activity)

    print("\nGitHub contributor activity:")

    for author, dates in contributor_activity.items():
        print("Contributor:", author)

        for date, count in dates.items():
            print(date, "-", count, "commits")

        print()

    plot_contributor_heatmap(contributor_activity)



if __name__ == "__main__":
    main()
