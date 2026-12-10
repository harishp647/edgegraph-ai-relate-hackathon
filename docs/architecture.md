# EdgeGraph AI architecture

```mermaid
flowchart LR
  subgraph A["Alienware Windows — hackathon app"]
    UI["Streamlit :8507"] --> GRAPH["Relate embedded .rl graph"]
    UI --> HTTP["HTTP status reader"]
    UI --> EX["Optional grounded explainer"]
    GRAPH --> CY["Cypher multi-hop traversals"]
  end
  subgraph J["Jetson Orin Nano — existing services"]
    HTTP --> MON["FastAPI monitoring :8000"]
    HTTP --> LLM["FastAPI LLM gateway :8002"]
    HTTP --> VIS["YOLO service :8001"]
    EX --> LLM
    LLM --> LLAMA["llama.cpp :8080 (localhost only)"]
  end
```

## Graph schema

```mermaid
flowchart LR
  D["Device: Jetson"] -->|HOSTS| G["Service: LLM Gateway"]
  D -->|HOSTS| M["Service: Monitoring API"]
  D -->|HOSTS| L["Service: llama.cpp"]
  D -->|HOSTS| V["Service: YOLO API"]
  S["Symptom: LLM offline"] -->|AFFECTS| G
  S -->|SUGGESTS| C["Check: inspect llama.cpp"]
  G -->|DEPENDS_ON| L
  L -->|LOADS| Q["Model: Qwen GGUF"]
  V -->|LOADS| Y["Model: YOLO11n"]
```

Relate stores the graph in `data/edgegraph.rl`. In demo mode, scenario inputs are synthetic, while nodes, relationship edges and diagnosis traversals are read from the real persisted graph. In live mode the existing Jetson endpoints provide observations and Relate supplies the context. Neither graph edges nor model output should be described as a verified root cause. A Qwen explanation is optional; no Neo4j Aura credentials or cloud keys are required.

## Design decisions
- **Relate is essential:** real queries via `MATCH`, `AFFECTS`, `DEPENDS_ON`, `LOADS`, and `SUGGESTS`; not just a diagram.
- **Reproducible:** demo works without Jetson, LLM API, or cloud services.
- **Separation:** Alienware stores knowledge; Jetson supplies live observations and optional local inference.
- **Safety:** no shell-command execution, no API credentials, do not expose Jetson services on public Internet.
- **Limitations:** handcrafted graph knowledge; no automatic causal discovery or persistent telemetry-history ingestion.
