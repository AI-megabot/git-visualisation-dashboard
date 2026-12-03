import streamlit as st
from urllib.parse import urlparse
from github_api import get_repository
from gitlab_api import get_repository as get_gitlab_repository
from github_api import get_commits
from data_processing import (
    process_github_commits,
    count_commits_by_date,
    count_commits_by_author_and_date
)
from github_api import get_commit_details
from data_processing import process_commit_churn, count_churn_by_date
import plotly.graph_objects as go
from gitlab_api import get_commits as get_gitlab_commits
from data_processing import process_gitlab_commits
from gitlab_api import get_commit_details as get_gitlab_commit_details
from datetime import date, timedelta
from urllib.error import HTTPError, URLError

st.set_page_config(page_title="Git Visualisation Dashboard", layout="wide")

st.title("Git Visualisation Dashboard")

st.write("Explore GitHub and GitLab repository activity through interactive visualisations.")

st.subheader("Select a Repository")

repository_url = st.text_input(
    "Repository URL",
    placeholder="https://github.com/python/cpython"
)

if st.button("Load Repository"):
    st.session_state["loaded_repository_url"] = repository_url.strip()

if st.session_state.get("loaded_repository_url"):
    if st.session_state["loaded_repository_url"]:
        parsed_url = urlparse(st.session_state["loaded_repository_url"])
        path_parts = parsed_url.path.strip("/").split("/")

        if parsed_url.scheme != "https":
            st.error("Please enter a valid HTTPS repository URL.")

        elif parsed_url.netloc.lower() == "github.com":
            if len(path_parts) == 2 and all(path_parts):
                owner = path_parts[0]
                repository_name = path_parts[1]

                try:
                    repository = get_repository(owner, repository_name)

                    st.success("GitHub repository loaded successfully!")
                    st.write("Repository:", repository["full_name"])
                    st.write("Description:", repository["description"])
                    st.write("Default branch:", repository["default_branch"])
                    commits = get_commits(owner, repository_name)
                    processed_commits = process_github_commits(commits)

                    date_filter = st.selectbox(
                        "Filter commit activity",
                        ["All available", "Last 7 days", "Last 30 days", "Last 90 days"],
                        key="github_date_filter"
                    )

                    if date_filter != "All available":
                        days = int(date_filter.split()[1])
                        cutoff_date = date.today() - timedelta(days=days)

                        processed_commits = [
                            commit for commit in processed_commits
                            if date.fromisoformat(commit["date"][:10]) >= cutoff_date
                        ]

                    commit_activity = count_commits_by_date(processed_commits)

                    st.subheader("Commit Activity Timeline")

                    if commit_activity:
                        st.line_chart(commit_activity, x_label="Date", y_label="Number of Commits")
                    else:
                        st.info("No commit activity available.")

                    contributor_activity = count_commits_by_author_and_date(processed_commits)

                    st.subheader("Contributor Activity Heatmap")

                    if contributor_activity:
                        authors = list(contributor_activity.keys())
                        dates = sorted({
                            date
                            for activity in contributor_activity.values()
                            for date in activity
                        })

                        if dates:
                            activity_matrix = []

                            for author in authors:
                                activity_matrix.append([
                                    contributor_activity[author].get(date, 0)
                                    for date in dates
                                ])

                            figure = go.Figure(data=go.Heatmap(
                                z=activity_matrix,
                                x=dates,
                                y=authors,
                                colorscale="Blues",
                                colorbar=dict(title="Number of Commits"),
                                hovertemplate="Contributor: %{y}<br>Date: %{x}<br>Commits: %{z}<extra></extra>"
                            ))

                            figure.update_layout(
                                title="Contributor Activity",
                                xaxis_title="Date",
                                yaxis_title="Contributor"
                            )

                            st.plotly_chart(figure, use_container_width=True)
                        else:
                            st.info("No contributor activity available.")

                    else:
                        st.info("No contributor activity available.")

                    st.subheader("Commit Churn")

                    churn_records = []

                    for commit in processed_commits[::20][:5]:
                        commit_details = get_commit_details(owner, repository_name, commit["sha"])
                        churn_data = process_commit_churn(commit_details)
                        churn_records.append(churn_data)

                    daily_churn = count_churn_by_date(churn_records)

                    if daily_churn:
                        dates = list(daily_churn.keys())
                        additions = [daily_churn[date]["additions"] for date in dates]
                        deletions = [daily_churn[date]["deletions"] for date in dates]

                        figure = go.Figure()

                        figure.add_trace(go.Scatter(
                            x=dates,
                            y=additions,
                            mode="lines+markers",
                            name="Lines added",
                            hovertemplate="Date: %{x}<br>Lines added: %{y}<extra></extra>"
                        ))

                        figure.add_trace(go.Scatter(
                            x=dates,
                            y=deletions,
                            mode="lines+markers",
                            name="Lines deleted",
                            hovertemplate="Date: %{x}<br>Lines deleted: %{y}<extra></extra>"
                        ))

                        figure.update_layout(
                            title="GitHub Commit Churn",
                            xaxis_title="Date",
                            yaxis_title="Number of Lines",
                            hovermode="x unified"
                        )

                        st.plotly_chart(figure, use_container_width=True)

                    else:
                        st.info("No commit churn data available.")

                except HTTPError as error:
                    if error.code == 404:
                        st.error("GitHub repository not found. Check the URL or repository visibility.")
                    elif error.code == 403:
                        st.error("GitHub access denied or API rate limit reached. Check your token.")
                    elif error.code == 401:
                        st.error("GitHub authentication failed. Check your access token.")
                    elif error.code == 429:
                        st.error("GitHub API rate limit reached. Please try again later.")
                    else:
                        st.error(f"GitHub API error: {error.code}")
                except URLError:
                    st.error("Unable to connect to GitHub. Check your internet connection.")
                except Exception as error:
                    st.error(f"Unable to load GitHub repository: {error}")

            else:
                st.error("Please enter a valid GitHub repository URL.")

        elif parsed_url.netloc.lower() == "gitlab.com":
            if len(path_parts) >= 2 and all(path_parts):
                project_path = "/".join(path_parts)

                try:
                    repository = get_gitlab_repository(project_path)

                    st.success("GitLab repository loaded successfully!")
                    st.write("Repository:", repository["path_with_namespace"])
                    st.write("Description:", repository["description"])
                    st.write("Default branch:", repository["default_branch"])

                    commits = get_gitlab_commits(project_path)
                    processed_commits = process_gitlab_commits(commits)

                    date_filter = st.selectbox(
                        "Filter commit activity",
                        ["All available", "Last 7 days", "Last 30 days", "Last 90 days"],
                        key="gitlab_date_filter"
                    )

                    if date_filter != "All available":
                        days = int(date_filter.split()[1])
                        cutoff_date = date.today() - timedelta(days=days)

                        processed_commits = [
                            commit for commit in processed_commits
                            if date.fromisoformat(commit["date"][:10]) >= cutoff_date
                        ]

                    commit_activity = count_commits_by_date(processed_commits)

                    st.subheader("Commit Activity Timeline")

                    if commit_activity:
                        st.line_chart(
                            commit_activity,
                            x_label="Date",
                            y_label="Number of Commits"
                        )
                    else:
                        st.info("No commit activity available.")

                    contributor_activity = count_commits_by_author_and_date(processed_commits)

                    st.subheader("Contributor Activity Heatmap")

                    if contributor_activity:
                        authors = list(contributor_activity.keys())
                        dates = sorted({
                            date
                            for activity in contributor_activity.values()
                            for date in activity
                        })

                        if dates:
                            activity_matrix = []

                            for author in authors:
                                activity_matrix.append([
                                    contributor_activity[author].get(date, 0)
                                    for date in dates
                                ])

                            figure = go.Figure(data=go.Heatmap(
                                z=activity_matrix,
                                x=dates,
                                y=authors,
                                colorscale="Blues",
                                colorbar=dict(title="Number of Commits"),
                                hovertemplate="Contributor: %{y}<br>Date: %{x}<br>Commits: %{z}<extra></extra>"
                            ))

                            figure.update_layout(
                                title="Contributor Activity",
                                xaxis_title="Date",
                                yaxis_title="Contributor"
                            )

                            st.plotly_chart(figure, use_container_width=True)
                        else:
                            st.info("No contributor activity available.")
                    else:
                        st.info("No contributor activity available.")

                    st.subheader("Commit Churn")

                    churn_records = []

                    for commit in processed_commits[::20][:5]:
                        commit_details = get_gitlab_commit_details(project_path, commit["sha"])
                        churn_records.append({
                            "date": commit["date"][:10],
                            "additions": commit_details["stats"]["additions"],
                            "deletions": commit_details["stats"]["deletions"]
                        })

                    daily_churn = count_churn_by_date(churn_records)

                    if daily_churn:
                        dates = list(daily_churn.keys())
                        additions = [daily_churn[date]["additions"] for date in dates]
                        deletions = [daily_churn[date]["deletions"] for date in dates]

                        figure = go.Figure()

                        figure.add_trace(go.Scatter(
                            x=dates,
                            y=additions,
                            mode="lines+markers",
                            name="Lines added",
                            hovertemplate="Date: %{x}<br>Lines added: %{y}<extra></extra>"
                        ))

                        figure.add_trace(go.Scatter(
                            x=dates,
                            y=deletions,
                            mode="lines+markers",
                            name="Lines deleted",
                            hovertemplate="Date: %{x}<br>Lines deleted: %{y}<extra></extra>"
                        ))

                        figure.update_layout(
                            title="GitLab Commit Churn",
                            xaxis_title="Date",
                            yaxis_title="Number of Lines",
                            hovermode="x unified"
                        )

                        st.plotly_chart(figure, use_container_width=True)
                    else:
                        st.info("No commit churn data available.")

                except HTTPError as error:
                    if error.code == 404:
                        st.error("GitLab repository not found. Check the URL or repository visibility.")
                    elif error.code == 429:
                        st.error("GitLab API rate limit reached. Please try again later.")
                    elif error.code in (401, 403):
                        st.error("GitLab access denied. The repository may require authentication.")
                    else:
                        st.error(f"GitLab API error: {error.code}")
                except URLError:
                    st.error("Unable to connect to GitLab. Check your internet connection.")
                except Exception as error:
                    st.error(f"Unable to load GitLab repository: {error}")

            else:
                st.error("Please enter a valid GitLab repository URL.")

        else:
            st.error("Only GitHub and GitLab repository URLs are supported.")
