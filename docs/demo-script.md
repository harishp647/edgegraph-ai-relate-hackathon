# Two-minute demo script (record after running and testing)

**0:00–0:15** — State the problem: ordinary monitoring shows alarms; it doesn't connect those alarms to infrastructure dependencies.

**0:15–0:35** — Show the persisted Relate `.rl` file, node/edge counts and the graph architecture. Explain graph-native Cypher storage.

**0:35–1:10** — Select the simulated "LLM Gateway unavailable" case. Point to graph traversal: Symptom → AFFECTS → LLM Gateway → DEPENDS_ON → llama.cpp → LOADS → Qwen. Explain SUGGESTS check nodes.

**1:10–1:30** — Select "High Jetson RAM usage". Show a different symptom path and the suggested memory check. Explain simulation is clearly labeled and reproducible without hardware.

**1:30–1:45** — If Jetson is available, switch to live mode and show CPU/RAM/health statuses, reading from existing FastAPI services.

**1:45–2:00** — Show reproducible README, tests, Relate topic, and conclude: "Connected context makes operational alerts actionable, without inventing root cause."

Don't claim real inference or a live Jetson connection when recording a demo-mode-only run.
