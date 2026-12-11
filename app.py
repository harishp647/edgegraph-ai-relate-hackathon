"""EdgeGraph AI — streamlit dashboard, real Relate-powered graph queries."""
import os
import requests
import streamlit as st

from graph_store import ensure_graph, graph_counts, graph_edges, diagnose, scenarios
from jetson_client import fetch_status, demo_status, detect_symptoms
from ai_explainer import explain_with_jetson

st.set_page_config(page_title="EdgeGraph AI | Relate Hackathon", page_icon="🔗", layout="wide")
st.title("🔗 EdgeGraph AI")
st.caption("Explain infrastructure incidents through connected knowledge, not isolated error messages.")

with st.sidebar:
    st.header("Data source")
    # A stable URL makes the video demonstration repeatable.
    requested_mode = st.query_params.get("mode", "demo")
    mode = st.radio("Mode", ["Demo (simulated)", "Live Jetson"],
                    index=1 if requested_mode == "live" else 0)
    ip = st.text_input("Jetson LAN IP", os.getenv("JETSON_IP", "192.168.1.170"))
    st.caption("Demo uses explicit synthetic metrics. Live mode requires accessible LAN APIs.")
    enable_ai = st.checkbox("Optional local Qwen explanation", value=False,
                            help="Requires the Jetson LLM gateway on port 8002 to be online.")
    st.divider()
    st.markdown("[GitHub repository](https://github.com/harishp647/edgegraph-ai-relate-hackathon)")
    st.markdown("[Official Relate Python tutorial](https://graphacademy.neo4j.com/courses/relate-get-started-python/)")

try:
    path = ensure_graph()
    counts = graph_counts()
    cases = scenarios()
    edges = graph_edges()
except Exception as exc:
    st.error("Relate initialization/query failed: " + str(exc))
    st.info("Install requirements, confirm the relate-db Python API, and review docs/troubleshooting.md.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Knowledge graph nodes", counts["nodes"])
b.metric("Graph relationships", counts["relationships"])
c.metric("Graph storage", "Persistent .rl")
st.caption("Node and relationship counts are queried from Relate. The graph file is created locally, not committed.")

names = {entry["name"]: entry["key"] for entry in cases}
# Accept a shareable demo URL, e.g. /?scenario=high_ram.
# This keeps browser recording independent of fragile Streamlit dropdown selectors.
requested_case = st.query_params.get("scenario", "")
case_names = list(names)
default_index = next(
    (i for i, label in enumerate(case_names) if names[label] == requested_case), 0
)
choice = st.selectbox("What-if scenario (for demo)", case_names, index=default_index)
if mode == "Demo (simulated)":
    status = demo_status(names[choice])
    st.warning("SIMULATED DEMO: No actual Jetson metrics or service checks are used.")
else:
    status = fetch_status(ip)
    st.info("LIVE MODE: Service statuses and telemetry come from actual HTTP requests.")

st.subheader("1. Observed signals")
cols = st.columns(3)
for col, name in zip(cols, ("monitor", "llm", "vision")):
    col.metric(name.upper(), status.get(name, "unknown").upper())
metrics = status.get("metrics") or {}
if metrics:
    a, b, c = st.columns(3)
    a.metric("CPU", f"{metrics.get('cpu_usage_percent', 'n/a')}%")
    b.metric("RAM", f"{metrics.get('ram_usage_percent', 'n/a')}%")
    c.metric("GPU", f"{metrics.get('gpu_usage_percent', 'n/a')}%")

st.subheader("Jetson Orin Nano — edge AI capabilities")
cap1, cap2, cap3 = st.columns(3)
with cap1:
    st.markdown("**System telemetry · :8000**")
    st.caption("FastAPI + psutil + tegrastats: actual CPU, RAM, GPU and temperatures in Live mode.")
with cap2:
    st.markdown("**YOLO11n computer vision · :8001**")
    st.caption("GPU-accelerated object detection. This dashboard checks API health, not image inference.")
with cap3:
    st.markdown("**Local Qwen LLM · :8002**")
    st.caption("Qwen2.5-1.5B-Instruct via llama.cpp on Jetson :8080. This dashboard checks gateway health.")

if mode == "Live Jetson":
    st.caption("LIVE Jetson service health: monitoring = {0}, vision = {1}, LLM = {2}.".format(
        status.get("monitor", "unknown"), status.get("vision", "unknown"), status.get("llm", "unknown")))
else:
    st.caption("DEMO MODE: service labels describe real implemented capabilities; the displayed health and metrics are simulated.")

symptoms = detect_symptoms(status)
st.subheader("2. Cypher dependency analysis")
if not symptoms:
    st.success("No configured incident symptom detected.")
else:
    for key in symptoms:
        report = diagnose(key)
        with st.expander(report["symptom"], expanded=True):
            st.write("Affected services: " + ", ".join(report["affected"]))
            for dep in report["dependencies"]:
                st.write(f"**{dep['service']} → DEPENDS_ON → {dep['dependency']}**")
            for model in report["models"]:
                st.write(f"**{model['dependency']} → LOADS → {model['model']}**")
            for check in report["checks"]:
                st.write(f"Check {check['priority']}: {check['action']}")
            if not report["dependencies"]:
                st.caption("No DEPENDS_ON edge for this symptom; see SUGGESTS checks.")
            st.caption("Graph relationships suggest investigation order; they do not establish root cause.")
            if enable_ai and mode == "Live Jetson" and status.get("llm") == "online":
                if st.button("Explain with local Qwen", key="ai_" + key):
                    try:
                        st.info(explain_with_jetson(ip, report))
                    except (requests.RequestException, KeyError, ValueError) as exc:
                        st.error("LLM explanation unavailable: " + str(exc))
            elif enable_ai:
                st.caption("Local LLM explanation requires live mode and a healthy port 8002.")

st.subheader("3. Knowledge graph connections")
st.dataframe(edges, use_container_width=True, hide_index=True)
st.caption("All rows above are retrieved from the persistent Relate graph using Cypher MATCH queries.")
st.markdown("**Why the graph matters:** A symptom is connected to services, their dependencies, deployed models and recommended checks. "
            "A relational list of isolated alerts would not expose these traversals without joins and relationship modeling.")
