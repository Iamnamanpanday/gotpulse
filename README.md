# GitPulse

GitPulse is a live GitHub profile analytics dashboard. Enter a public GitHub username to explore profile metrics, repository languages, rankings, update trends, and stars versus forks. Search, filter, and sort repositories, then export the matching results as CSV.

The dashboard fetches public profile and repository data from the GitHub REST API. No GitHub token is required.

## Run locally

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

## Overview video

The 20-second product introduction is available at [`media/GitPulse-overview.mp4`](media/GitPulse-overview.mp4).