from evidence import options
from research import Problem, notes, required


OPEN_EVENTS = {"proposed", "grounded", "contrasted", "in_review", "reformulation"}


def assessment(data, actor):
    return dict(decision=options([data.get("decision")], {"accept_result", "reject_result", "request_follow_up"})[0],
                reasons=required(data.get("reasons")),
                adequacy=options([data.get("adequacy")], {"adequate", "limited", "insufficient"})[0],
                follow_up=notes(data.get("follow_up", [])), reviewer=actor)


def inbox(r, db, project):
    events = {item["id"]: item for item in r.latest(db, "events", project) if item["state"] in OPEN_EVENTS}
    runs = r.latest(db, "runs", project)
    result = []
    for cycle in r.latest(db, "cycles", project):
        if cycle["state"] not in {"awaiting_human_review", "awaiting_review"}:
            continue
        history = cycle.get("history", [])
        outcome = history[-1].get("outcome") if history else None
        proposals = [events.pop(ident) for ident in (outcome or {}).get("events", []) if ident in events]
        result.append(dict(kind="cycle", id=cycle["id"], version=cycle["version"], priority=1, rationale=cycle["reason"],
                           targets=cycle.get("passages", [cycle["trigger"]]), alternatives=cycle["analysis_candidates"]
                           if cycle.get("analysis_candidates") else cycle["candidates"],
                           dependencies=cycle.get("plan", {}).get("dependencies", {}) if cycle.get("plan") else {},
                           outcome=outcome, proposals=proposals, state=cycle["state"]))
    for event in events.values():
        result.append(dict(kind="event", id=event["id"], version=event["version"], priority=2,
                           rationale=event["argument"], targets=event["refs"], consequences=event.get("consequences"),
                           proposals=[event], state=event["state"]))
    for run in runs:
        if (run.get("execution_origin") != "transport_test" and run.get("outcome")
                and not run.get("cycle") and not run["events"] and not run.get("assessment")):
            result.append(dict(kind="run", id=run["id"], version=run["version"], priority=2,
                               rationale=run["outcome"]["justification"], targets=run["outcome"]["refs"],
                               consequences=run["outcome"]["consequences"], outcome=run["outcome"], state="awaiting_review"))
    for link in r.latest(db, "links", project):
        if link["state"] == "proposed" and (link.get("evidence") or link.get("complexity")):
            evidence = link.get("evidence") or link["complexity"]
            result.append(dict(kind="link", id=link["id"], version=link["version"], priority=3,
                               rationale=evidence.get("justification") or evidence["rationale"],
                               targets=[link["left"], link["right"]], state=link["state"]))
    return sorted(result, key=lambda item: item["priority"])


def review_run(r, db, project, actor, ident, data):
    run = r.get(db, "runs", project, ident)
    if (run["version"] != data.get("version") or run.get("assessment") or run.get("cycle") or run["events"]
            or not run.get("outcome") or run.get("execution_origin") == "transport_test"):
        raise Problem("Seleccione la versión vigente de un resultado independiente pendiente.", 409)
    decision = assessment(data, actor)
    result = r.put(db, "runs", project, actor, dict(run, assessment=decision), ident, run["version"] + 1)
    r.audit(db, project, actor, "cognitive.result_evaluated", run=ident, assessment=decision)
    return result
