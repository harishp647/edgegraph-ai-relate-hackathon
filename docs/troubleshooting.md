# Troubleshooting

**ImportError: relate** — Activate the Python 3.11 environment and run `python -m pip install -r requirements.txt`.

**Relate API mismatch** — Confirm `python -c "import relate; print(relate.__version__)"`, then cross-check the official Python tutorial. The integration test requires a real local `.rl` file.

**Can't reach Jetson** — Select Demo mode. For live mode, confirm Jetson IP and run its existing FastAPI processes on ports 8000, 8001 and 8002. Test `curl.exe http://192.168.1.170:8000/system-info` in PowerShell.

**Local Qwen not responding** — The optional explanation uses port 8002 and depends on llama.cpp on Jetson port 8080. Graph diagnosis is independent; keep checkbox off.

**Empty data or schema errors** — Delete only your local `data/edgegraph.rl` development database (when no important data), restart Streamlit, and let `ensure_graph` seed the graph. Do not commit operational databases or private telemetry.

**Streamlit reruns** — `ensure_graph` checks count before seeding, avoiding duplicated nodes. The graph uses a single local file; avoid multiple concurrent processes writing to it.

**Queries not supported by installed Relate build** — Inspect the failing statement, installed Relate version, and official GraphAcademy guide. Do not claim successful execution until the real integration test passes.

**No network access** — Demo mode never connects to Jetson; only the optional live mode does. The Python dependencies still need installation at least once.
