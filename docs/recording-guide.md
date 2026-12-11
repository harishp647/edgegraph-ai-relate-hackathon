# Automated two-minute demo recording

Use this on **Alienware Windows PowerShell**, not Jetson. Playwright records the real local Streamlit dashboard, switches two explicitly simulated scenarios, and briefly shows the public GitHub README. Recording is **silent**; generate your narration in ElevenLabs and combine it with the screen video in Clipchamp.

### Prerequisites

- EdgeGraph AI runs at `http://localhost:8507` in a **separate** terminal.
- Relate database initialized (15 nodes and 16 relationships in first seed).
- Python 3.11 recording virtual environment and Playwright installed.

### Start the dashboard

```powershell
cd "D:\0.AIProjects\GitHubData\edgegraph-ai-relate-hackathon"
# In a dedicated terminal with a working Streamlit+Relate environment:
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8507
```

**Note:** If `.venv` has a Python 3.14/3.11 standard-library mismatch, keep it unchanged and use a separate Python 3.11 environment with `pip install -r requirements.txt` to launch Streamlit.

### Set up recording environment (once)

```powershell
py -3.11 -m venv .venv-recording
.\.venv-recording\Scripts\python.exe -m pip install playwright
.\.venv-recording\Scripts\python.exe -m playwright install chromium
```

Skip `py -3.11 -m venv .venv-recording` if it already exists and Python 3.11 works there.

### Pull and record

```powershell
git pull --ff-only origin main
.\.venv-recording\Scripts\python.exe record_demo.py
```

The Chrome browser opens and records around **112 seconds** of actual UI. File: `recordings/<id>.webm`. Inspect the video before publishing—especially that the scenario changes worked and no browser errors appeared. It is intentionally local: do not expose port 8507 publicly.

### Finish with ElevenLabs and Clipchamp

1. Paste the hackathon narration into ElevenLabs Text to Speech and download its MP3.
2. Open Clipchamp, import the `.webm` and MP3, add both to the timeline and align the voice.
3. Trim or stretch scenes to keep the export **under 120 seconds**, export 1080p MP4.
4. Upload as Unlisted to YouTube, inspect from a private browser, and link it in Devpost.

**Accuracy:** demo CPU/RAM/service status shown by the recorder is simulated. The graph database and Cypher traversals are real. The script does not fake live hardware interaction.

### Troubleshooting

- **Cannot connect to localhost**: launch Streamlit in another terminal first.
- **Scenario option not found**: inspect your actual `app.py` options; Streamlit markup may vary with version.
- **Video missing**: close the browser cleanly to flush `.webm`; inspect `recordings/`.
- **UI too small**: browser uses 1440x900. Set Windows screen scaling appropriately or edit the viewport.
- **GitHub page blocked**: replace the final GitHub navigation with a static README shot or remove it; the core demo recording still works.
