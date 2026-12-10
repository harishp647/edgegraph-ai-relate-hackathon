"""Relate-backed knowledge graph: use Cypher to explain dependency paths."""
from pathlib import Path
import os

import relate

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("EDGEGRAPH_DB", str(ROOT / "data" / "edgegraph.rl")))
SEED = ROOT / "seed.cypher"


def ensure_graph(path=None):
    """Create a durable .rl store and seed its sample nodes exactly once."""
    location = Path(path) if path else DB_PATH
    location.parent.mkdir(parents=True, exist_ok=True)
    with relate.connect(str(location)) as conn:
        total = conn.execute("MATCH (n) RETURN count(n) AS n").single()["n"]
        if total == 0:
            conn.execute(SEED.read_text(encoding="utf-8"))
    return str(location)


def graph_counts(path=None):
    with relate.connect(str(path or DB_PATH), read_only=True) as conn:
        nodes = conn.execute("MATCH (n) RETURN count(n) AS n").single()["n"]
        relationships = conn.execute("MATCH ()-[r]->() RETURN count(r) AS n").single()["n"]
    return {"nodes": nodes, "relationships": relationships}


def graph_edges(path=None):
    """Every displayed edge comes from the persisted graph, not a UI constant."""
    with relate.connect(str(path or DB_PATH), read_only=True) as conn:
        rows = conn.execute(
            "MATCH (a)-[r]->(b) "
            "RETURN a.name AS source, type(r) AS relation, b.name AS target"
        )
        return [dict(row) for row in rows]


def scenarios(path=None):
    with relate.connect(str(path or DB_PATH), read_only=True) as conn:
        rows = conn.execute(
            "MATCH (s:Symptom) RETURN s.key AS key, s.name AS name"
        )
        return [dict(row) for row in rows]


def diagnose(symptom_key, path=None):
    """Read symptoms, affected services, dependencies and checks via Cypher."""
    with relate.connect(str(path or DB_PATH), read_only=True) as conn:
        target_rows = conn.execute(
            "MATCH (s:Symptom {key: $key})-[:AFFECTS]->(service:Service) "
            "RETURN s.name AS symptom, service.name AS affected",
            {"key": symptom_key},
        )
        targets = [dict(row) for row in target_rows]
        if not targets:
            return {"symptom": symptom_key, "affected": [], "dependencies": [], "models": [],
                    "checks": [], "found": False}
        affected = [r["affected"] for r in targets]
        dependency_rows = conn.execute(
            "MATCH (s:Symptom {key: $key})-[:AFFECTS]->(service:Service)"
            "-[:DEPENDS_ON]->(dependency:Service) "
            "RETURN service.name AS service, dependency.name AS dependency",
            {"key": symptom_key},
        )
        dependencies = [dict(r) for r in dependency_rows]
        model_rows = conn.execute(
            "MATCH (s:Symptom {key: $key})-[:AFFECTS]->(service:Service)"
            "-[:DEPENDS_ON]->(dependency:Service)-[:LOADS]->(model:Model) "
            "RETURN service.name AS service, dependency.name AS dependency, model.name AS model",
            {"key": symptom_key},
        )
        models = [dict(r) for r in model_rows]
        checks = [
            dict(r) for r in conn.execute(
                "MATCH (s:Symptom {key: $key})-[:SUGGESTS]->(c:Check) "
                "RETURN c.name AS action, c.priority AS priority ORDER BY priority",
                {"key": symptom_key},
            )
        ]
    return {"symptom": targets[0]["symptom"], "affected": affected,
            "dependencies": dependencies, "models": models,
            "checks": checks, "found": True}
