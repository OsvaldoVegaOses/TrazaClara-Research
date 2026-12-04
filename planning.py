"""Versioned plans for the supervised cycle."""
from evidence import mapping, options
from research import Problem, required


def snapshot(r, db, project, candidates):
    objects = {obj["id"]: obj for obj in r.latest(db, "objects", project)}
    used = set()
    pending = [ref for item in candidates for ref in [item["subject"], *item["inputs"]]]
    while pending:
        ref = pending.pop()
        if ref["id"] in used:
            continue
        used.add(ref["id"])
        item = r.get(db, "objects", project, ref["id"], ref["version"])
        pending.extend(item["refs"])
        pending.extend(item.get("classification", {}).get("provenance", {}).get("dependencies", []))

    def versions(rows):
        return {row["id"]: row["version"] for row in rows}

    links = [row for row in r.latest(db, "links", project)
             if row["left"]["id"] in used or row["right"]["id"] in used]
    endpoints = {ref["id"] for link in links for ref in (link["left"], link["right"])}
    profiles = [row for row in r.latest(db, "epistemic", project) if row["subject"]["id"] in used]
    charters = r.latest(db, "charters", project)
    methods = r.latest(db, "profiles", project)
    events = [row for row in r.latest(db, "events", project)
              if row.get("after") and row["after"]["id"] in used | endpoints]
    return dict(objects=versions(objects[ident] for ident in used | endpoints),
                links=versions(links), epistemic=versions(profiles), events=versions(events),
                charter=charters[-1]["version"] if charters else None,
                methodology=methods[-1]["version"] if methods else None)


def build(r, db, project, candidates, policy, previous=None, data=None):
    data = data or {}
    raw = mapping(data.get("dependencies", {}))
    codes = {item["operation"] for item in candidates}
    if set(raw) - codes:
        raise Problem("Las dependencias deben pertenecer al plan.")
    dependencies = {code: options(raw.get(code, []), codes - {code}) for code in sorted(codes)}
    for code in codes:
        pending, visited = list(dependencies[code]), set()
        while pending:
            dependency = pending.pop()
            if dependency == code:
                raise Problem("Las dependencias de ejecución no pueden formar ciclos.")
            if dependency not in visited:
                visited.add(dependency)
                pending.extend(dependencies[dependency])
    return dict(version=(previous or {}).get("version", 0) + 1, state=snapshot(r, db, project, candidates),
                candidates=candidates, dependencies=dependencies, budget=dict(tasks=policy.get("max_tasks", 1),
                    project_tasks=policy.get("max_project_tasks", 30)),
                reason=required(data.get("reason", "Evaluación de pasajes para un plan supervisado.")))


def fresh(r, db, project, plan):
    return not plan or plan["state"] == snapshot(r, db, project, plan["candidates"])


def completed_dependencies(candidate, plan, history):
    needed = set(plan["dependencies"][candidate["operation"]]) if plan else set()
    completed = {entry["candidate"]["operation"] for entry in history
                 if entry.get("outcome", {}).get("state") == "completed"
                 and entry.get("assessment", {}).get("decision") == "accept_result"}
    return needed <= completed
