# EdgeGraph AI — Connected Troubleshooting with Relate by Neo4j

> Relate by Neo4j Hackathon · An embedded graph database connects operational symptoms to affected services, dependencies, models, and next investigation steps.

**Live project:** This repository is a prototype. Integration tests and actual Jetson live-mode verification are pending. Demo scenarios use explicitly **simulated** metrics, but graph traversals run against the **real local Relate database**.

## Why build it?

A monitoring panel can say *LLM Gateway offline*. EdgeGraph AI uses graph connections to show **LLM Gateway → DEPENDS_ON → llama.cpp → LOADS → Qwen** and suggests which components to investigate. The relationships provide context, not proof of a root cause.

## What makes Relate essential?

- `relate-db` embedded Python engine; no Aura instance, credentials, or hosted Neo4j needed.
- Durable local `data/edgegraph.rl` database created on first run.
- Cypher `CREATE` seeds real `Device`, `Service`, `Model`, `Symptom` and `Check` nodes with `HOSTS`, `DEPENDS_ON`, `LOADS`, `AFFECTS`, and `SUGGESTS` edges.
- Graph `MATCH` queries discover affected services, multi-hop dependencies, models, recommended checks, and graph edges. Not a simulated JSON lookup.
- Repeatable what-if demo and optional real Jetson Orin Nano monitoring.
- Optional local Qwen explanation only if a live LLM service is available.

## Architecture

```mermaid
flowchart LR
    U["Streamlit UI :8507 (Alienware)"] --> R["Relate embedded database (.rl)"]
    U --> C["HTTP status client"]
    R --> Q["Cypher multi-hop graph traversal"]
    C --> M["Jetson FastAPI :8000 telemetry"]
    C --> L["Jetson FastAPI :8002 LLM health"]
    C --> V["Jetson FastAPI :8001 YOLO health"]
    U -. "optional grounded explanation" .-> L
    L --> X["llama.cpp / Qwen local model :8080"]
```

Detailed diagrams: [docs/architecture.md](docs/architecture.md).

## Setup — Alienware (Windows PowerShell)

Python 3.11 recommended. Install dependencies and launch the UI:

```powershell
git clone https://github.com/harishp647/edgegraph-ai-relate-hackathon.git
cd edgegraph-ai-relate-hackathon
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8507
```

Open **http://127.0.0.1:8507** and keep **Demo (simulated)** selected. Pick "LLM Gateway unavailable" and examine Relate graph traversals and suggested checks. The first run creates `data/edgegraph.rl` automatically. It is excluded from Git because it is generated, local demo data. For a repeatable seed, see [seed.cypher](seed.cypher).

If Python activation is preferred, use `.\.venv\Scripts\Activate.ps1`. Direct venv Python commands above avoid PowerShell activation policy problems.

## Optional real Jetson

Run existing services from [AI Engineering Lab](https://github.com/harishp647/ai-engineering-lab), separately on the Jetson:
- Project 2 FastAPI monitoring on **port 8000** (required for live telemetry)
- Project 4 YOLO service on **8001** (optional health check)
- Project 5 local LLM FastAPI gateway on **8002**, which uses localhost llama.cpp **8080** (optional Qwen explanation)

Use **Live Jetson** in the sidebar and set its LAN IP (previously `192.168.1.170`). Only use it on a trusted LAN. You may check availability with `curl.exe http://192.168.1.170:8000/system-info` on Windows.

## Demo / judging

1. Run Streamlit in Demo mode. Show persistent graph node/relationship counts.
2. Pick **LLM Gateway unavailable**. Explain the Symptom → Service → Dependency → Model graph traversal and remediation checks.
3. Pick **High Jetson RAM usage**. Show a different graph-based investigation path.
4. View the full Relate graph edges in the table.
5. If available, switch to Live Jetson and show actual monitoring. **Do not present simulation as real telemetry.**
6. Keep the demo video within the official hackathon duration.

[2-minute demo storyboard](docs/demo-script.md) · [Submission checklist](docs/submission-checklist.md) · [Troubleshooting](docs/troubleshooting.md)

## File map

| File | Responsibility |
|---|---|
| `app.py` | Streamlit UI and incident workflow |
| `graph_store.py` | Relate persistence and parameterized multi-hop Cypher |
| `seed.cypher` | Repeatable graph model |
| `jetson_client.py` | Real Jetson HTTP reads and explicitly synthetic demo fixtures |
| `ai_explainer.py` | Optional grounded explanation via local Qwen |
| `test_graph_store.py` | Relate integration tests |
| `test_jetson_client.py` | Synthetic scenarios and detection unit tests |
| `docs/` | Architecture, troubleshooting, demo script, submission checklist |

## Scope and transparency

This new project uses existing Jetson monitoring, YOLO and llama.cpp endpoints from the prior AI Engineering Lab, while graph schema, Relate persistence/queries, incident mapping and hackathon UI are the new hackathon implementation. The app does not autonomously repair services, execute commands, infer causality or require cloud AI keys.

### AI-assisted development and model attribution

This hackathon prototype was developed with AI-assisted **code references and implementation guidance from OpenAI ChatGPT (GPT-6)** during the current development sessions. ChatGPT assisted with Python/Relate integration examples, Cypher graph design, Streamlit UI scaffolding, debugging, README and architecture documentation, and Playwright recording automation. The maintainer is responsible for reviewing the code, running the app, testing the integration, and submitting the project. This attribution does not imply that every line was authored or independently verified by GPT-6.

**Other tools and models used:** ElevenLabs (AI-generated demo narration); **Qwen2.5-1.5B-Instruct Q4_K_M** (optional local Jetson LLM via llama.cpp); **YOLO11n** (optional Jetson computer vision service); **Relate by Neo4j** (embedded graph database, not a generative AI model). The running service-health checks in the dashboard do not themselves perform YOLO inference or Qwen text generation.

**Hackathon:** [Relate by Neo4j Devpost](https://relate.devpost.com/). Add the GitHub topic **`relate`** in repository settings, record a genuine demo, and submit before **December 11, 2026 at 6:00 PM PST / 9:00 PM EST**.

## License

No license has been selected yet. Add an OSI-approved license if you intend to allow reuse.
