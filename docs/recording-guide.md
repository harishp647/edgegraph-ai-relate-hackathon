# Automated two-minute demo recording

Use this on **Alienware Windows PowerShell**, not Jetson. Playwright records the real local Streamlit dashboard, switches two explicitly simulated scenarios, shows Jetson Orin Nano capabilities and **real CPU/RAM/GPU telemetry when monitoring port 8000 is reachable**, and briefly shows the public GitHub README. Recording is **silent**; generate your narration in ElevenLabs and combine it with the screen video in Clipchamp.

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

The Chrome browser opens and records approximately **100–120 seconds** of actual UI, depending on loading time. It probes the real Jetson monitoring endpoint before starting and only includes **LIVE Jetson** when it receives a valid response. Otherwise, it stays clearly labelled **SIMULATED** and shows the Jetson feature overview. Set the current Jetson LAN IP with `$env:JETSON_IP = '192.168.1.170'` if necessary. File: `recordings/<id>.webm`. Inspect the video before publishing—especially that the scenario changes worked and no browser errors appeared. It is intentionally local: do not expose port 8507 publicly.

### Finish with ElevenLabs and Clipchamp

1. Paste the hackathon narration into ElevenLabs Text to Speech and download its MP3.
2. Open Clipchamp, import the `.webm` and MP3, add both to the timeline and align the voice.
3. Trim or stretch scenes to keep the export **under 120 seconds**, export 1080p MP4.
4. Upload as Unlisted to YouTube, inspect from a private browser, and link it in Devpost.

**Accuracy:** the LLM-failure and RAM-pressure scenarios are **always simulated**. The graph database and Cypher traversals are real. The Jetson segment uses live metrics and real API health checks **only when monitoring has passed the preflight**; otherwise, it shows labelled simulated data and Jetson features. YOLO health is not an object-detection inference demonstration, and LLM health is not a text-generation demonstration.

### Troubleshooting

- **Cannot connect to localhost**: launch Streamlit in another terminal first.
- **Scenario option not found**: inspect your actual `app.py` options; Streamlit markup may vary with version.
- **Video missing**: close the browser cleanly to flush `.webm`; inspect `recordings/`.
- **UI too small**: browser uses 1440x900. Set Windows screen scaling appropriately or edit the viewport.
- **GitHub page blocked**: replace the final GitHub navigation with a static README shot or remove it; the core demo recording still works.

### Jetson-enhanced narration (for ElevenLabs)

Use this narration only after reviewing whether your video included live Jetson data. If preflight failed, **replace** the live sentence with: "The same application can connect to a Jetson Orin Nano through FastAPI for live telemetry and local AI services; this demonstration uses simulated operating conditions."

> Hi, I'm presenting EdgeGraph AI for the Relate by Neo4j Hackathon. Monitoring dashboards show failures, but they often miss the relationships between components. This application uses an embedded Relate graph to connect devices, services, AI models, symptoms and investigation steps. Here are fifteen nodes and sixteen relationships stored in the graph database. We simulate an unavailable LLM gateway. Cypher follows its dependency on llama.cpp, which loads the Qwen language model, and returns relevant troubleshooting checks. Next we simulate high Jetson memory usage, and the graph recommends inspecting RAM and system telemetry. My NVIDIA Jetson Orin Nano hosts a FastAPI monitoring service for CPU, RAM and GPU statistics, a YOLO computer-vision API and a local Qwen language-model gateway. **When live status is visible:** This view now reads real Jetson telemetry and checks those service endpoints over my local network. Finally, the graph relationships and source code are available in the public repository. EdgeGraph AI transforms isolated alerts into connected, inspectable troubleshooting context—without pretending it knows the root cause. Thanks for watching.

Aim for **under 120 seconds** after combining the narration and video. The script does not directly call YOLO detection or generate Qwen text during recording.
