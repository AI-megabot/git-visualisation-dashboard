import matplotlib.pyplot as plt


def plot_commit_activity(commit_activity):
    dates = list(commit_activity.keys())
    counts = list(commit_activity.values())

    plt.figure(figsize=(10, 5))
    plt.plot(dates, counts, marker="o")

    plt.title("GitHub Commit Activity")
    plt.xlabel("Date")
    plt.ylabel("Number of Commits")

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def plot_contributor_heatmap(contributor_activity):
    authors = list(contributor_activity.keys())
    dates = sorted({
        date
        for activity in contributor_activity.values()
        for date in activity
    })

    if not authors or not dates:
        print("No contributor activity to display.")
        return

    activity_matrix = []

    for author in authors:
        activity_matrix.append([
            contributor_activity[author].get(date, 0)
            for date in dates
        ])

    plt.figure(figsize=(10, 5))
    plt.imshow(activity_matrix, cmap="Blues", aspect="auto")

    plt.title("GitHub Contributor Activity Heatmap")
    plt.xlabel("Date")
    plt.ylabel("Contributor")

    plt.xticks(range(len(dates)), dates, rotation=45)
    plt.yticks(range(len(authors)), authors)

    plt.colorbar(label="Number of Commits")
    plt.tight_layout()
    plt.show()

def plot_commit_churn(daily_churn):
    if not daily_churn:
        print("No commit churn data to display.")
        return

    dates = list(daily_churn.keys())
    additions = [daily_churn[date]["additions"] for date in dates]
    deletions = [daily_churn[date]["deletions"] for date in dates]

    plt.figure(figsize=(10, 5))
    plt.plot(dates, additions, marker="o", label="Lines added")
    plt.plot(dates, deletions, marker="o", label="Lines deleted")

    plt.title("GitHub Commit Churn")
    plt.xlabel("Date")
    plt.ylabel("Number of Lines")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.show()