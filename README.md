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

LinkedIn video exports and voiceover files are kept locally in `media/` and are intentionally excluded from Git.