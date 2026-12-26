import html

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from analytics import (
    language_distribution,
    total_forks,
    total_stars,
)
from github_api import get_repos, get_user


st.set_page_config(
    page_title="GitPulse · GitHub analytics",
    page_icon="G",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500;600&family=Geist:wght@400;500;600;700&display=swap');

    :root {
        color-scheme: dark;
        --bg: #101010;
        --surface: #181818;
        --border: #292929;
        --text: #f5f5f5;
        --muted: #909090;
        --accent: #f97316;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background: var(--bg);
        color: var(--text);
        font-family: "Geist", Inter, sans-serif;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMainBlockContainer"] {
        max-width: 1320px;
        padding: 36px 48px 64px;
    }
    [data-testid="stSidebar"], [data-testid="stToolbar"] { display: none; }
    p, label, [data-testid="stMarkdownContainer"] { color: var(--text); }
    [data-testid="stCaptionContainer"], .muted { color: var(--muted) !important; }

    .brand-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 28px;
        margin-bottom: 34px;
        border-bottom: 1px solid var(--border);
    }
    .brand-lockup { display: flex; align-items: center; gap: 11px; }
    .brand-mark {
        display: grid;
        place-items: center;
        width: 32px;
        height: 32px;
        border-radius: 7px;
        background: var(--accent);
        color: #17100b;
        font-weight: 700;
        font-size: 16px;
    }
    .brand-name { font-size: 17px; font-weight: 600; letter-spacing: -0.4px; }
    .brand-note, .eyebrow, .mono {
        font-family: "Geist Mono", Consolas, monospace;
        font-size: 11px;
        letter-spacing: 0.04em;
        color: var(--muted);
    }
    .api-state { display: flex; align-items: center; gap: 8px; color: var(--muted); font-size: 12px; }
    .api-dot { width: 7px; height: 7px; border-radius: 50%; background: #65a878; }
    .intro h1 { font-size: clamp(28px, 3vw, 38px); letter-spacing: -1.5px; margin: 0 0 8px; }
    .intro p { color: var(--muted); margin: 0 0 25px; font-size: 14px; }

    [data-testid="stForm"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 18px 20px 12px;
        margin-bottom: 30px;
    }
    [data-testid="stTextInput"] input {
        background: #111;
        border-color: #343434;
        border-radius: 6px;
        min-height: 42px;
    }
    [data-testid="stTextInput"] input:focus {
        border-color: var(--accent);
        box-shadow: 0 0 0 1px var(--accent);
    }
    [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a,
    [data-testid="stDownloadButton"] button {
        min-height: 40px;
        border-radius: 6px;
        font-weight: 600;
        transition: background-color 180ms ease, border-color 180ms ease, transform 180ms ease;
    }
    [data-testid="stFormSubmitButton"] button {
        background: var(--accent);
        border-color: var(--accent);
        color: #17100b;
    }
    [data-testid="stFormSubmitButton"] button:hover { background: #ff8a3d; border-color: #ff8a3d; }
    [data-testid="stLinkButton"] a, [data-testid="stDownloadButton"] button {
        background: #202020;
        border: 1px solid #383838;
        color: var(--text);
    }
    [data-testid="stLinkButton"] a:hover, [data-testid="stDownloadButton"] button:hover {
        border-color: #686868;
        color: var(--text);
    }

    .section-label { margin: 30px 0 14px; }
    .profile-block {
        display: flex;
        align-items: flex-start;
        gap: 22px;
        padding: 22px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 8px;
    }
    .profile-copy h2 { margin: 0 0 5px; font-size: 23px; letter-spacing: -0.6px; }
    .profile-copy p { color: var(--muted); margin: 0 0 13px; font-size: 14px; }
    .profile-meta { display: flex; flex-wrap: wrap; gap: 8px 20px; color: #b0b0b0; font-size: 12px; }
    [data-testid="stImage"] img { border-radius: 7px; }

    [data-testid="stMetric"] {
        padding: 16px 18px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 8px;
        min-height: 98px;
    }
    [data-testid="stMetricLabel"] p {
        color: var(--muted) !important;
        font-size: 12px;
        font-weight: 500;
    }
    [data-testid="stMetricValue"] { font-size: 25px; letter-spacing: -0.6px; }
    [data-testid="stMetricDelta"] { display: none; }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--surface);
        border-color: var(--border);
        border-radius: 8px;
    }
    [data-testid="stVerticalBlockBorderWrapper"] h3 { font-size: 15px; letter-spacing: -0.2px; }
    .repo-heading {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 28px 0 12px;
    }
    .repo-heading h3 { margin: 0; font-size: 17px; }
    .repo-row {
        padding: 14px 16px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 7px;
        margin-bottom: 8px;
    }
    .repo-name { font-weight: 600; font-size: 14px; margin-bottom: 4px; }
    .repo-description { color: var(--muted); font-size: 12px; line-height: 1.5; }
    .repo-detail { color: #b3b3b3; font-size: 12px; padding-top: 11px; }
    .repo-detail span { margin-right: 15px; }
    [data-testid="stSelectbox"] > div > div,
    [data-testid="stTextInput"] > div > div {
        border-radius: 6px;
    }
    [data-testid="stSlider"] [data-baseweb="slider"] > div > div { background: var(--accent); }
    .empty-state {
        padding: 48px 24px;
        border: 1px dashed #343434;
        border-radius: 8px;
        text-align: center;
        color: var(--muted);
    }
    .empty-state strong { display: block; color: var(--text); font-size: 15px; margin-bottom: 6px; }
    .skeleton {
        height: 12px;
        margin: 12px 0;
        border-radius: 4px;
        background: linear-gradient(90deg, #202020 25%, #292929 50%, #202020 75%);
        background-size: 200% 100%;
        animation: shimmer 1.2s ease-in-out infinite;
    }
    @keyframes shimmer { to { background-position: -200% 0; } }
    @media (max-width: 700px) {
        [data-testid="stMainBlockContainer"] { padding: 24px 18px 42px; }
        .brand-bar { margin-bottom: 25px; padding-bottom: 20px; }
        .brand-note { display: none; }
        .profile-block { padding: 16px; gap: 14px; }
        .profile-copy h2 { font-size: 19px; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="brand-bar">
        <div class="brand-lockup">
            <div class="brand-mark" aria-hidden="true">G</div>
            <span class="brand-name">GitPulse</span>
            <span class="brand-note">DEVELOPER ANALYTICS</span>
        </div>
        <div class="api-state"><span class="api-dot"></span> Live GitHub data</div>
    </div>
    <div class="intro">
        <h1>Read your work at a glance.</h1>
        <p>A clear picture of your public repositories, activity, and the languages you use.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("profile_search"):
    query_col, action_col = st.columns([4, 1], vertical_alignment="bottom")
    with query_col:
        username = st.text_input(
            "GitHub username",
            placeholder="e.g. torvalds",
            value=st.session_state.get("github_username", ""),
        )
    with action_col:
        submitted = st.form_submit_button("Analyze profile", width="stretch")

loading_slot = st.empty()

if submitted:
    normalized_username = username.strip()
    st.session_state.github_username = normalized_username
    st.session_state.profile_error = None
    st.session_state.profile_data = None

    if not normalized_username:
        st.session_state.profile_error = "Enter a GitHub username to get started."
    else:
        loading_slot.markdown(
            """
            <div class="repo-row" aria-label="Loading profile">
                <div class="skeleton" style="width: 24%"></div>
                <div class="skeleton" style="width: 58%"></div>
                <div class="skeleton" style="width: 40%"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.spinner("Fetching public profile and repositories…"):
            try:
                profile = get_user(normalized_username)
                repositories = get_repos(normalized_username)
                st.session_state.profile_data = (profile, repositories)
            except requests.HTTPError as error:
                response = error.response
                if response is not None and response.status_code == 404:
                    st.session_state.profile_error = "That GitHub user could not be found."
                else:
                    st.session_state.profile_error = (
                        "GitHub could not complete the request. Check the API rate limit and try again."
                    )
            except requests.RequestException:
                st.session_state.profile_error = (
                    "Could not connect to GitHub. Check your connection and try again."
                )
        loading_slot.empty()

if st.session_state.get("profile_error"):
    st.error(st.session_state.profile_error)

profile_data = st.session_state.get("profile_data")
if not profile_data:
    st.markdown(
        """
        <div class="empty-state">
            <strong>Your dashboard starts with a username.</strong>
            Public profile and repository data is fetched directly from GitHub.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

user, repos = profile_data
name = user.get("name") or user.get("login") or st.session_state.github_username
bio = user.get("bio") or "No bio has been added to this profile."
location = user.get("location") or "Location not specified"
company = user.get("company") or ""

st.markdown(
    '<div class="section-label eyebrow">PROFILE OVERVIEW</div>',
    unsafe_allow_html=True,
)
avatar_col, details_col, link_col = st.columns([0.8, 4.2, 1.1], vertical_alignment="center")
with avatar_col:
    st.image(user.get("avatar_url"), width=76)
with details_col:
    details = [html.escape(location)]
    if company:
        details.append(html.escape(company))
    details.append(f"@{html.escape(user.get('login', ''))}")
    st.markdown(
        f"""
        <div class="profile-copy">
            <h2>{html.escape(name)}</h2>
            <p>{html.escape(bio)}</p>
            <div class="profile-meta">{' <span>·</span> '.join(details)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with link_col:
    st.link_button("View profile", user["html_url"], width="stretch")

st.markdown('<div class="section-label eyebrow">AT A GLANCE</div>', unsafe_allow_html=True)
metric_columns = st.columns(5)
metrics = (
    ("Repositories", len(repos)),
    ("Followers", user.get("followers", 0)),
    ("Following", user.get("following", 0)),
    ("Stars", total_stars(repos)),
    ("Forks", total_forks(repos)),
)
for column, (label, value) in zip(metric_columns, metrics):
    column.metric(label, f"{value:,}")

ranking_col, language_col = st.columns([1.25, 1], gap="medium")
with language_col:
    with st.container(border=True):
        st.markdown("### Languages")
        languages = language_distribution(repos)
        if languages:
            language_chart = px.pie(
                names=list(languages.keys()),
                values=list(languages.values()),
                hole=0.7,
                color_discrete_sequence=[
                    "#f97316", "#f5b041", "#a8c686", "#5b9bd5",
                    "#c084fc", "#e87979", "#63b3a2",
                ],
            )
            language_chart.update_traces(
                textposition="inside",
                textinfo="percent",
                marker=dict(line=dict(color="#181818", width=3)),
                hovertemplate="%{label}: %{value} repos<extra></extra>",
            )
            language_chart.update_layout(
                height=280,
                margin=dict(t=10, b=10, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Geist, sans-serif", color="#c8c8c8", size=11),
                legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center"),
                showlegend=True,
            )
            st.plotly_chart(language_chart, width="stretch", config={"displayModeBar": False})
        else:
            st.markdown(
                '<div class="empty-state">No language data is available yet.</div>',
                unsafe_allow_html=True,
            )

with ranking_col:
    with st.container(border=True):
        st.markdown("### Repository ranking")
        available_metrics = {
            "Stars": ("stargazers_count", "stars"),
            "Forks": ("forks_count", "forks"),
            "Watchers": ("watchers_count", "watchers"),
            "Size": ("size", "KB"),
        }
        control_col, count_col = st.columns([1.5, 1])
        with control_col:
            ranking_metric = st.selectbox("Rank by", list(available_metrics))
        with count_col:
            ranking_count = st.slider(
                "Show top",
                min_value=1,
                max_value=max(1, min(10, len(repos))),
                value=max(1, min(5, len(repos))),
            )
        metric_field, metric_unit = available_metrics[ranking_metric]
        ranked_repos = sorted(
            repos,
            key=lambda repo: repo.get(metric_field, 0),
            reverse=True,
        )[:ranking_count]
        if ranked_repos and any(repo.get(metric_field, 0) for repo in ranked_repos):
            repository_chart = px.bar(
                x=[repo.get(metric_field, 0) for repo in reversed(ranked_repos)],
                y=[repo["name"] for repo in reversed(ranked_repos)],
                orientation="h",
                labels={"x": ranking_metric, "y": ""},
                color_discrete_sequence=["#f97316"],
            )
            repository_chart.update_traces(
                marker_line_width=0,
                hovertemplate=f"%{{y}}: %{{x:,}} {metric_unit}<extra></extra>",
            )
            repository_chart.update_layout(
                height=280,
                margin=dict(t=10, b=28, l=10, r=15),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Geist, sans-serif", color="#c8c8c8", size=11),
                xaxis=dict(showgrid=True, gridcolor="#292929", zeroline=False, title=ranking_metric),
                yaxis=dict(showgrid=False, title=None),
                bargap=0.42,
            )
            st.plotly_chart(
                repository_chart,
                width="stretch",
                config={"displayModeBar": True, "displaylogo": False},
            )
        else:
            st.markdown(
                f'<div class="empty-state">No {ranking_metric.lower()} data to rank yet.</div>',
                unsafe_allow_html=True,
            )

activity_col, engagement_col = st.columns([1, 1], gap="medium")
with activity_col:
    with st.container(border=True):
        st.markdown("### Repository updates")
        months_choice = st.selectbox("Time range", [3, 6, 12], index=2, format_func=lambda n: f"Last {n} months")
        month_periods = pd.period_range(
            end=pd.Timestamp.now().to_period("M"),
            periods=months_choice,
            freq="M",
        )
        update_counts = {period: 0 for period in month_periods}
        for repo in repos:
            updated_at = pd.to_datetime(repo.get("updated_at"), utc=True, errors="coerce")
            if not pd.isna(updated_at):
                update_period = updated_at.tz_convert(None).to_period("M")
                if update_period in update_counts:
                    update_counts[update_period] += 1
        update_chart_data = pd.DataFrame(
            {
                "Month": [period.start_time for period in month_periods],
                "Updated repositories": [update_counts[period] for period in month_periods],
            }
        )
        update_chart = px.bar(
            update_chart_data,
            x="Month",
            y="Updated repositories",
            color_discrete_sequence=["#f97316"],
        )
        update_chart.update_traces(
            marker_line_width=0,
            hovertemplate="%{x|%b %Y}: %{y} repos<extra></extra>",
        )
        update_chart.update_layout(
            height=280,
            margin=dict(t=10, b=28, l=10, r=15),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Geist, sans-serif", color="#c8c8c8", size=11),
            xaxis=dict(showgrid=False, title=None, tickformat="%b"),
            yaxis=dict(showgrid=True, gridcolor="#292929", zeroline=False, title="Repos"),
            bargap=0.42,
        )
        st.plotly_chart(
            update_chart,
            width="stretch",
            config={"displayModeBar": True, "displaylogo": False},
        )

with engagement_col:
    with st.container(border=True):
        st.markdown("### Stars vs. forks")
        engagement_data = [
            {
                "Repository": repo["name"],
                "Stars": repo.get("stargazers_count", 0),
                "Forks": repo.get("forks_count", 0),
                "Language": repo.get("language") or "Other",
            }
            for repo in repos
            if repo.get("stargazers_count", 0) or repo.get("forks_count", 0)
        ]
        if engagement_data:
            engagement_chart = px.scatter(
                pd.DataFrame(engagement_data),
                x="Stars",
                y="Forks",
                hover_name="Repository",
                hover_data=["Language"],
                color_discrete_sequence=["#f97316"],
            )
            engagement_chart.update_traces(
                marker=dict(size=11, opacity=0.82, line=dict(color="#101010", width=1)),
                hovertemplate="<b>%{hovertext}</b><br>Stars: %{x:,}<br>Forks: %{y:,}<extra></extra>",
            )
            engagement_chart.update_layout(
                height=280,
                margin=dict(t=10, b=28, l=10, r=15),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Geist, sans-serif", color="#c8c8c8", size=11),
                xaxis=dict(showgrid=True, gridcolor="#292929", zeroline=False),
                yaxis=dict(showgrid=True, gridcolor="#292929", zeroline=False),
            )
            st.plotly_chart(
                engagement_chart,
                width="stretch",
                config={"displayModeBar": True, "displaylogo": False},
            )
        else:
            st.markdown(
                '<div class="empty-state">Stars and forks will appear here when repositories have engagement.</div>',
                unsafe_allow_html=True,
            )

st.markdown(
    '<div class="repo-heading"><h3>Repositories</h3></div>',
    unsafe_allow_html=True,
)
search_col, language_filter_col, sort_col, display_col = st.columns([2, 1, 1.2, 1])
with search_col:
    repo_query = st.text_input("Find a repository", placeholder="Search by name or description")
with language_filter_col:
    repository_languages = sorted({repo.get("language") or "Other" for repo in repos})
    selected_language = st.selectbox("Language", ["All languages"] + repository_languages)
with sort_col:
    sort_option = st.selectbox("Sort by", ["Recently updated", "Most stars", "Most forks", "Name"])

filtered_repos = [
    repo
    for repo in repos
    if (
        selected_language == "All languages"
        or (repo.get("language") or "Other") == selected_language
    )
    and repo_query.strip().casefold()
    in f"{repo.get('name', '')} {repo.get('description') or ''}".casefold()
]
sort_fields = {
    "Recently updated": ("updated_at", True),
    "Most stars": ("stargazers_count", True),
    "Most forks": ("forks_count", True),
    "Name": ("name", False),
}
sort_field, sort_reverse = sort_fields[sort_option]
if sort_field in ("stargazers_count", "forks_count"):
    filtered_repos.sort(key=lambda repo: repo.get(sort_field, 0), reverse=sort_reverse)
elif sort_field == "name":
    filtered_repos.sort(
        key=lambda repo: repo.get(sort_field, "").casefold(),
        reverse=sort_reverse,
    )
else:
    filtered_repos.sort(
        key=lambda repo: repo.get(sort_field) or "",
        reverse=sort_reverse,
    )

with display_col:
    max_display_count = max(1, min(25, len(repos)))
    display_count = st.slider(
        "Max shown",
        min_value=1,
        max_value=max_display_count,
        value=min(10, max_display_count),
    )

repo_title_col, export_col = st.columns([4, 1], vertical_alignment="center")
with repo_title_col:
    st.markdown(
        f'<div class="muted" style="padding: 8px 0 12px">{len(filtered_repos)} of {len(repos)} repositories</div>',
        unsafe_allow_html=True,
    )
with export_col:
    if filtered_repos:
        report = pd.DataFrame(
            [
                {
                    "Repository": repo["name"],
                    "Language": repo["language"],
                    "Stars": repo["stargazers_count"],
                    "Forks": repo["forks_count"],
                    "Watchers": repo.get("watchers_count", 0),
                    "Size (KB)": repo.get("size", 0),
                    "Updated": repo.get("updated_at", ""),
                    "URL": repo["html_url"],
                }
                for repo in filtered_repos
            ]
        )
        st.download_button(
            "Export results",
            data=report.to_csv(index=False),
            file_name=f"{st.session_state.github_username}_repositories.csv",
            mime="text/csv",
            width="stretch",
        )

if not filtered_repos:
    st.markdown(
        '<div class="empty-state"><strong>No matching repositories.</strong>Try another search or language filter.</div>',
        unsafe_allow_html=True,
    )
else:
    for repo in filtered_repos[:display_count]:
        repo_name = html.escape(repo["name"])
        description = html.escape(repo.get("description") or "No description provided.")
        language = html.escape(repo.get("language") or "Other")
        updated = html.escape((repo.get("updated_at") or "")[:10] or "Unknown")
        row_col, action_col = st.columns([5, 0.8], vertical_alignment="center")
        with row_col:
            st.markdown(
                f"""
                <div class="repo-row">
                    <div class="repo-name">{repo_name}</div>
                    <div class="repo-description">{description}</div>
                    <div class="repo-detail">
                        <span>{language}</span>
                        <span>★ {repo['stargazers_count']:,}</span>
                        <span>⑂ {repo['forks_count']:,}</span>
                        <span>Updated {updated}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with action_col:
            st.link_button("Open", repo["html_url"], width="stretch")
