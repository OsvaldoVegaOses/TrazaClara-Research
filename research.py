import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
from uuid import UUID, uuid4

KINDS = set("question line reflection source fragment concept observation hypothesis memo claim controversy".split())
RELATIONS = set("supports contradicts derives_from contextualizes operationalizes responds_to refines supersedes questions relates_to".split())
COMPLEX_RELATIONS = set("hypothetical_influence interdependence enabling_condition constraining_condition proposed_mechanism feedback multiscale temporal_dependency emergence".split())
RELATIONS.update(COMPLEX_RELATIONS)
ORIGINAL = {"reflection", "source", "fragment", "observation"}
ADVANCES = {f"AV{i:02}" for i in range(1, 9)}
ACTION_ROLES = {
    "read": {"owner", "researcher", "reviewer"},
    "contribute": {"owner", "researcher"},
    "review": {"owner", "reviewer"},
    "govern": {"owner"},
    "search": {"owner", "researcher"},
    "execute": {"owner", "researcher"},
}
TRANSITIONS = {
    "proposed": {"ground": "grounded", "contrast": "contrasted", "review": "in_review",
                 "accept": "incorporated", "reject": "rejected", "reformulate": "reformulation"},
    "grounded": {"contrast": "contrasted", "review": "in_review"},
    "contrasted": {"review": "in_review"},
    "in_review": {"accept": "incorporated", "reject": "rejected", "reformulate": "reformulation"},
    "reformulation": {"resubmit": "proposed"},
    "incorporated": {"supersede": "superseded"},
}


class Problem(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def new_id():
    return uuid4().hex


def now():
    return datetime.now(timezone.utc).isoformat()


def required(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 50000:
        raise Problem("Se requiere texto de 1 a 50.000 caracteres.")
    return value.strip()


def notes(value):
    if not isinstance(value, list) or len(value) > 100:
        raise Problem("Se requiere una lista de textos.")
    return [required(item) for item in value]


class Research:
    def __init__(self, path):
        self.path = path
        with self.transaction() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > 8:
                raise RuntimeError("La base requiere una versión más reciente de TrazaClara.")
            if version == 0:
                for table in ("projects", "objects", "events", "decisions", "activity", "tasks", "runs", "links"):
                    db.execute(f"""CREATE TABLE {table}(
                        seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                        version INTEGER NOT NULL, body TEXT NOT NULL,
                        UNIQUE(project,id,version))""")
                db.execute("CREATE TABLE members(project TEXT, actor TEXT, PRIMARY KEY(project,actor))")
                db.execute("PRAGMA user_version=1")
            if version < 2:
                for table in ("profiles", "assessments", "triangulations"):
                    db.execute(f"""CREATE TABLE {table}(
                        seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                        version INTEGER NOT NULL, body TEXT NOT NULL,
                        UNIQUE(project,id,version))""")
                db.execute("PRAGMA user_version=2")
            if version < 3:
                db.execute("""CREATE TABLE operations(
                    seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                    version INTEGER NOT NULL, body TEXT NOT NULL, UNIQUE(project,id,version))""")
                db.execute("PRAGMA user_version=3")
            if version < 4:
                for table in ("epistemic", "charters", "cycles", "bibliography"):
                    db.execute(f"""CREATE TABLE {table}(
                        seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                        version INTEGER NOT NULL, body TEXT NOT NULL, UNIQUE(project,id,version))""")
                db.execute("ALTER TABLE members ADD COLUMN role TEXT NOT NULL DEFAULT 'researcher'")
                for row in self.rows(db, "projects"):
                    if row.get("actor"):
                        db.execute("UPDATE members SET role='owner' WHERE project=? AND actor=?",
                                   (row["id"], row["actor"]))
                    else:
                        db.execute("UPDATE members SET role='owner' WHERE project=? AND rowid=(SELECT min(rowid) FROM members WHERE project=?)",
                                   (row["id"], row["id"]))
                db.execute("PRAGMA user_version=4")
            if version < 5:
                db.execute("""CREATE TABLE documents(
                    seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                    version INTEGER NOT NULL, body TEXT NOT NULL, UNIQUE(project,id,version))""")
                db.execute("PRAGMA user_version=5")
            if version < 6:
                for table in ("complexity_plans", "fuzzy_sets", "memberships", "configurations"):
                    db.execute(f"""CREATE TABLE {table}(
                        seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                        version INTEGER NOT NULL, body TEXT NOT NULL, UNIQUE(project,id,version))""")
                db.execute("PRAGMA user_version=6")
            if version < 7:
                db.execute("""CREATE TABLE creation_requests(
                    actor TEXT NOT NULL, project TEXT NOT NULL, operation TEXT NOT NULL,
                    request TEXT NOT NULL, fingerprint TEXT NOT NULL, record TEXT NOT NULL,
                    PRIMARY KEY(actor,project,operation,request))""")
                db.execute("PRAGMA user_version=7")
            if version < 8:
                db.execute("""CREATE TABLE memory_reviews(
                    seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                    version INTEGER NOT NULL, body TEXT NOT NULL, UNIQUE(project,id,version))""")
                db.execute("PRAGMA user_version=8")

    @contextmanager
    def transaction(self, *, write=True):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            if not write:
                db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def rows(self, db, table, project=None):
        sql = f"SELECT body FROM {table}"
        args = ()
        if project is not None:
            sql += " WHERE project=?"
            args = (project,)
        return [json.loads(row[0]) for row in db.execute(sql + " ORDER BY seq", args)]

    def get(self, db, table, project, ident, version=None):
        sql = f"SELECT body FROM {table} WHERE project=? AND id=?"
        args = (project, ident)
        if version is not None:
            sql += " AND version=?"
            args += (version,)
        row = db.execute(sql + " ORDER BY version DESC LIMIT 1", args).fetchone()
        if row is None:
            raise Problem("Registro inexistente en este proyecto.", 404)
        return json.loads(row[0])

    def put(self, db, table, project, actor, data, ident=None, version=1):
        body = dict(data, id=ident or new_id(), project=project, actor=actor, date=now(), version=version)
        db.execute(f"INSERT INTO {table}(project,id,version,body) VALUES(?,?,?,?)",
                   (project, body["id"], version, json.dumps(body, ensure_ascii=False)))
        return body

    def audit(self, db, project, actor, kind, **details):
        return self.put(db, "activity", project, actor, dict(kind=kind, **details))

    def access(self, db, project, actor, action="read"):
        row = db.execute("SELECT role FROM members WHERE project=? AND actor=?", (project, actor)).fetchone()
        if not row:
            raise Problem("Proyecto inexistente.", 404)
        if row[0] not in ACTION_ROLES.get(action, set()):
            raise Problem("La membresía no autoriza esta acción.", 403)
        return row[0]

    def project(self, db, actor, title, subtitle="", ident=None):
        project = ident or new_id()
        result = self.put(db, "projects", project, actor,
                          dict(title=required(title), subtitle=required(subtitle) if subtitle else ""), project)
        db.execute("INSERT INTO members(project,actor,role) VALUES(?,?,'owner')", (project, actor))
        self.audit(db, project, actor, "project.created")
        return result

    def create_once(self, db, actor, project, table, data, create):
        request = required(data.pop("request_id"))
        if str(UUID(request)) != request:
            raise Problem("La clave de creación debe ser un UUID canónico.")
        fingerprint = sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        scope = (actor, project, table, request)
        previous = db.execute("SELECT fingerprint,record FROM creation_requests "
                              "WHERE actor=? AND project=? AND operation=? AND request=?", scope).fetchone()
        if previous:
            original, ident = previous
            if original != fingerprint:
                raise Problem("Esta clave de creación corresponde a otro contenido.", 409)
            return self.get(db, table, project or ident, ident, 1)
        result = create()
        db.execute("INSERT INTO creation_requests VALUES(?,?,?,?,?,?)", (*scope, fingerprint, result["id"]))
        return result

    def provenance(self, db, project, item):
        return (self.documentary_status(db, project, item)["provenance"]
                if item.get("documentary") else item["provenance"])

    def documentary_status(self, db, project, item):
        info = item["documentary"]
        document = self.documentary_record(db, "documents", project, {"id": info["document"], "version": info["version"]})
        text_origin = document.get("text_origin", "publication" if document.get("origin") == "pubmed_central" else "unclassified")
        pointer = document.get("source") or {}
        source = self.documentary_record(db, "objects", project, pointer) if pointer else {}
        cited = any(ref["id"] == source["id"] and ref["version"] == source["version"]
                    for ref in item["refs"]) if source.get("kind") == "source" else False
        verified = cited and source["provenance"] == "external_verified" and bool(source.get("verification"))
        if text_origin == "researcher_summary":
            provenance = "internal"
        elif text_origin == "publication" and verified and info.get("consulted_by") and document.get("origin") != "simulation":
            provenance = "external_verified"
        else:
            provenance = "external_pending"
        return dict(id=item["id"], version=item["version"], provenance=provenance,
                    text_origin=text_origin, source=pointer if cited else None, source_verified=verified)

    def documentary_record(self, db, table, project, pointer):
        try:
            return self.get(db, table, project, pointer["id"], pointer["version"])
        except Problem as error:
            if error.status != 404:
                raise
            return {}

    def references(self, db, project, refs):
        if not isinstance(refs, list) or len(refs) > 100:
            raise Problem("Las referencias deben ser una lista.")
        result = []
        for ref in refs:
            if not isinstance(ref, dict) or type(ref.get("version")) is not int or ref["version"] < 1:
                raise Problem("Cada referencia requiere ID y versión.")
            item = self.get(db, "objects", project, required(ref.get("id")), ref["version"])
            result.append(dict(id=item["id"], version=item["version"], kind=item["kind"],
                               provenance=self.provenance(db, project, item),
                               simulation=self.has_simulation(db, project, [item])))
        return result

    def has_simulation(self, db, project, objects, operations=(), *, derivations=None):
        if derivations is None:
            derivations = {}
            for link in self.latest(db, "links", project):
                if link["kind"] == "derives_from" and link["state"] != "rejected":
                    left, right = link["left"], link["right"]
                    derivations.setdefault((left["id"], left["version"]), []).append(right)
        pending = [("objects", ref) for ref in objects] + [("operations", ref) for ref in operations]
        visited = set()
        while pending:
            table, ref = pending.pop()
            key = (table, ref["id"], ref["version"])
            if key in visited:
                continue
            visited.add(key)
            row = self.get(db, table, project, ref["id"], ref["version"])
            if table == "operations":
                if row["origin"] == "simulation":
                    return True
                pending.extend(("objects", item) for item in row["inputs"])
                pending.extend(("operations", item) for item in row["parents"])
                continue
            if row.get("proposed_origin") == "simulation" or row.get("simulation_in_foundation"):
                return True
            dependencies = row.get("classification", {}).get("provenance", {}).get("dependencies", [])
            pending.extend(("objects", item) for item in row["refs"] + dependencies
                           + derivations.get((row["id"], row["version"]), []))
            if row.get("knowledge_event"):
                event = self.get(db, "events", project, row["knowledge_event"])
                pending.extend(("operations", item) for item in event.get("operations", []))
                if event.get("target"):
                    pending.append(("objects", event["target"]))
        return False

    def object(self, db, project, actor, data, *, catalog_metadata=False, documentary=None, observation_frame=None,
               new_id=None):
        from evidence import classification

        kind = data.get("kind")
        if not isinstance(kind, str) or kind not in KINDS:
            raise Problem("Tipo de objeto inválido.")
        content = required(data.get("text"))
        refs = self.references(db, project, data.get("refs", []))
        if kind == "fragment" and not any(ref["kind"] == "source" for ref in refs):
            raise Problem("Un fragmento requiere una versión de su fuente.")
        verification = data.get("verification")
        if verification is not None and kind != "source":
            raise Problem("Verifique la fuente original.")
        verification = required(verification) if verification is not None else None
        provenance = "external_pending" if kind == "source" else "internal"
        if verification:
            provenance = "external_verified"
        if kind == "fragment":
            provenance = ("external_verified" if all(
                ref["provenance"] == "external_verified" for ref in refs if ref["kind"] == "source")
                else "external_pending")
        if documentary:
            provenance = ("internal" if documentary["text_origin"] == "researcher_summary" else
                          "external_verified" if documentary["text_origin"] == "publication"
                          and documentary["source_verified"] else "external_pending")
        ident = data.get("id")
        version = 1
        previous = {}
        if ident:
            previous = self.get(db, "objects", project, required(ident))
            if previous["kind"] != kind or previous["version"] != data.get("version"):
                raise Problem("Tipo o versión del objeto incompatible.", 409)
            if previous.get("knowledge_event"):
                raise Problem("Proponga un evento para modificar conocimiento incorporado.", 409)
            if previous.get("observation_frame") and not observation_frame:
                raise Problem("Versione la observación con su marco de observación.", 409)
            if "refs" not in data:
                refs = previous["refs"]
            version = previous["version"] + 1
        profile = (classification(self, db, project, data["classification"]) if "classification" in data
                   else previous.get("classification", {}))
        dependencies = profile.get("provenance", {}).get("dependencies", [])
        item_data = dict(
            kind=kind, text=content, refs=refs, provenance=provenance,
            state="original" if kind in ORIGINAL else "exploratory", mode="exploratory",
            verification=verification, limitations=notes(data.get("limitations", [])),
            classification=profile,
            simulation_in_foundation=(
                catalog_metadata and data["bibliography"].get("mode") == "simulation"
                or bool(observation_frame and observation_frame["origin"] == "simulation")
                or self.has_simulation(db, project, refs + dependencies + ([previous] if previous else []))))
        if observation_frame:
            item_data["observation_frame"] = observation_frame
        if catalog_metadata:
            item_data["bibliography"] = data["bibliography"]
        elif previous.get("bibliography"):
            item_data["bibliography"] = previous["bibliography"]
        if documentary:
            item_data["documentary"] = documentary
        elif previous.get("documentary"):
            item_data["provenance"] = "external_pending"
        item = self.put(db, "objects", project, actor, item_data, ident or new_id, version)
        trigger = {"source": "source.registered", "fragment": "source.fragmented",
                   "hypothesis": "hypothesis.proposed", "controversy": "controversy.opened",
                   "reflection": "reflection.created"}.get(kind, "object.recorded")
        if version > 1:
            trigger = "evidence.updated"
            self.alert_review(db, project, actor, item)
        self.audit(db, project, actor, trigger, subject=item["id"], version=version)
        if profile.get("provenance", {}).get("dependencies"):
            self.audit(db, project, actor, "source.dependency_detected", subject=item["id"], version=version)
        return item

    def alert_review(self, db, project, actor, item):
        from epistemic import alert_profiles

        affected = {(item["id"], item["version"] - 1)}
        for candidate in self.rows(db, "objects", project):
            dependencies = candidate.get("classification", {}).get("provenance", {}).get("dependencies", [])
            if any((ref["id"], ref["version"]) in affected for ref in candidate["refs"] + dependencies):
                affected.add((candidate["id"], candidate["version"]))
        for event in self.latest(db, "events", project):
            if event["state"] != "incorporated":
                continue
            refs = event["refs"] + event["counterevidence"]
            for foundation in event.get("operations", []):
                operation = self.get(db, "operations", project, foundation["id"], foundation["version"])
                refs += operation["inputs"] + operation["output"]["counterevidence"]
            if any((ref["id"], ref["version"]) in affected for ref in refs):
                self.audit(db, project, actor, "review.alert", event=event["id"], evidence=item["id"])
        alert_profiles(self, db, project, actor, "evidence_updated", affected=affected)

    def latest(self, db, table, project):
        return list({row["id"]: row for row in self.rows(db, table, project)}.values())

    def object_status(self, objects, events, links):
        current = {row["id"]: row["version"] for row in objects}
        event_by_id = {row["id"]: row for row in events}
        incorporations = {row["id"]: row["decision"] for row in events if row["state"] == "incorporated"}
        disputed = set()
        for link in {row["id"]: row for row in links}.values():
            if link["kind"] == "contradicts" and link["state"] != "rejected":
                disputed.add((link["right"]["id"], link["right"]["version"]))
        result = []
        for obj in objects:
            event = event_by_id.get(obj.get("knowledge_event"))
            if obj["version"] != current[obj["id"]] or (event and event["state"] == "superseded"):
                status = "superseded"
            elif event and event["state"] == "incorporated":
                status = "authorized"
            else:
                status = "original" if obj["state"] == "original" else "exploratory"
            result.append(dict(id=obj["id"], version=obj["version"], status=status,
                               contested=(obj["id"], obj["version"]) in disputed,
                               event=event["id"] if event else None,
                               decision=event.get("decision") if event else None,
                               incorporation_decision=incorporations.get(obj.get("knowledge_event"))))
        return result

    def event(self, db, project, actor, data, ident=None):
        from complexity import advance_types
        from operations import Operations

        advances, recommended_types = advance_types(data.get("complexity_advances", []))
        types = data.get("types", recommended_types)
        if not isinstance(types, list) or not types or any(not isinstance(t, str) or t not in ADVANCES for t in types):
            raise Problem("Seleccione tipos AV01 a AV08.")
        refs = self.references(db, project, data.get("refs", []))
        if advances and (not refs or not set(recommended_types).issubset(types)):
            raise Problem("Documente insumos y tipos AV compatibles con los avances propuestos.")
        counter = self.references(db, project, data.get("counterevidence", []))
        target = self.references(db, project, [data["target"]])[0] if data.get("target") else None
        before = self.get(db, "objects", project, target["id"], target["version"]) if target else None
        if before and before["kind"] in ORIGINAL:
            raise Problem("Una transformación científica debe preservar el original.")
        kind = before["kind"] if before else data.get("kind", "concept")
        if not isinstance(kind, str) or kind not in KINDS - ORIGINAL:
            raise Problem("Tipo de transformación inválido.")
        operations = Operations(self).foundations(db, project, data.get("operations", []))
        if data.get("mode") == "formal" and not operations:
            raise Problem("La formalización debe conservar una operación de fundamento.")
        event = self.put(db, "events", project, actor, dict(
            title=required(data.get("title")), types=types, complexity_advances=advances,
            transformation=required(data.get("transformation")),
            argument=required(data.get("argument")), refs=refs, counterevidence=counter,
            before=before, target=target, kind=kind, state="proposed", origin=data.get("origin", "human"),
            operation=data.get("operation"), operations=operations,
            simulation_in_foundation=self.has_simulation(db, project, refs + ([target] if target else []), operations),
            mode="formal" if data.get("mode") == "formal" else "exploratory",
            limitations=notes(data.get("limitations", [])),
            consequences=required(data["consequences"]) if data.get("consequences") else "",
            proposed_by=actor), ident)
        self.audit(db, project, actor, "knowledge_event.proposed", event=event["id"])
        return event

    def review(self, db, project, actor, ident, data, *, human):
        if not human or actor.startswith("agent:"):
            raise Problem("La revisión requiere una identidad humana autenticada.", 403)
        event = self.get(db, "events", project, ident)
        if data.get("version") != event["version"]:
            raise Problem("La propuesta cambió. Revise la versión vigente.", 409)
        action = required(data.get("action"))
        state = TRANSITIONS.get(event["state"], {}).get(action)
        if not state:
            raise Problem("Transición del evento inválida.", 409)
        reason = required(data.get("reason"))
        if action == "resubmit":
            event["transformation"] = required(data.get("transformation"))
            event["argument"] = required(data.get("argument"))
            related = self.related_concept(db, project, event)
            if event["target"] or related:
                event["before"] = self.get(db, "objects", project, (related or event["target"])["id"])
                event["target"] = self.references(db, project, [event["before"]])[0]
        if action == "accept":
            from operations import Operations

            foundations = Operations(self).foundations(db, project, event.get("operations", []))
            target = event["target"]
            related = self.related_concept(db, project, event)
            if related and (not target or target["id"] != related["id"]):
                raise Problem("Reformule la propuesta sobre el concepto relacionado ya incorporado.", 409)
            if target and self.get(db, "objects", project, target["id"])["version"] != target["version"]:
                raise Problem("El objeto cambió. Reformule la propuesta.", 409)
            if event.get("mode") == "formal" and event["state"] != "in_review":
                raise Problem("Abra la revisión del evento antes de su incorporación formal.", 409)
            if event.get("mode") == "formal" and any(
                self.get(db, "operations", project, ref["id"])["state"] != "reviewed"
                or self.get(db, "operations", project, ref["id"], ref["version"])["mode"] != "formal"
                for ref in foundations
            ):
                raise Problem("Revise las operaciones formales que fundamentan la formalización.", 409)
            formation = None
            for foundation in foundations:
                if foundation["definition"] == "OP05" and event["kind"] == "concept":
                    operation = self.get(db, "operations", project, foundation["id"], foundation["version"])
                    formation = operation["output"]["details"]
            classification = (event["before"] or {}).get("classification", {})
            if any(ref["definition"] == "OP08" for ref in foundations):
                classification = dict(classification, level="analytical_interpretation",
                                      natures=classification.get("natures", []))
            event["simulation_in_foundation"] = event.get("simulation_in_foundation", False) or self.has_simulation(
                db, project, event["refs"] + ([target] if target else []), foundations)
            event["after"] = self.put(db, "objects", project, actor, dict(
                kind=event["kind"], text=event["transformation"], state="authorized",
                provenance="internal", limitations=event["limitations"], refs=event["refs"],
                knowledge_event=ident, proposed_origin=event["origin"], mode=event.get("mode", "exploratory"),
                simulation_in_foundation=event.get("simulation_in_foundation", False),
                concept_formation=formation or (event["before"] or {}).get("concept_formation"),
                classification=classification),
                target["id"] if target else None, target["version"] + 1 if target else 1)
            if target:
                self.alert_review(db, project, actor, event["after"])
                self.audit(db, project, actor, "evidence.updated", subject=target["id"],
                           version=event["after"]["version"])
        decision = self.put(db, "decisions", project, actor, dict(
            event=ident, evaluated=event["version"], action=action, reason=reason))
        event.update(state=state, decision=decision["id"])
        result = self.put(db, "events", project, actor, event, ident, event["version"] + 1)
        self.audit(db, project, actor, "knowledge_event.reviewed", event=ident, action=action)
        return result

    def related_concept(self, db, project, event):
        def baseline(row):
            operation = row.get("operation") or {}
            return (operation.get("baseline") or {}).get("event") if operation.get("concept_relation") == "refines" else None

        if event["kind"] != "concept":
            return None
        for row in self.latest(db, "events", project):
            if row.get("after") and (row["id"] == baseline(event) or baseline(row) == event["id"]):
                return row["after"]
        return None

    def link(self, db, project, actor, data):
        from evidence import relationship
        from epistemic import alert_profiles, scope

        kind = required(data.get("kind"))
        if kind not in RELATIONS:
            raise Problem("Relación inválida.")
        left, right = self.references(db, project, [data.get("left"), data.get("right")])
        evidence = relationship(self, db, project, data["evidence"], left, right) if "evidence" in data else None
        if right["kind"] == "claim" and kind in {"supports", "contradicts", "questions"} and evidence is None:
            raise Problem("Documente la función y fundamentación de la relación de evidencia.")
        complex_relation = None
        if kind in COMPLEX_RELATIONS:
            from evidence import mapping, options

            context = mapping(data.get("complexity"))
            statute = options([context.get("statute", "hypothetical")], {"hypothetical", "interpretive"})[0]
            if statute != "hypothetical" and kind in {"hypothetical_influence", "proposed_mechanism",
                                                     "enabling_condition", "constraining_condition"}:
                raise Problem("La influencia, condición o mecanismo propuesto mantiene estatuto hipotético.")
            dimensions = scope(context.get("scope", {}))
            if kind in {"feedback", "temporal_dependency"} and not dimensions["temporal"]:
                raise Problem("Identifique el horizonte o la secuencia temporal de la relación.")
            if kind == "multiscale" and not dimensions["social"] and not dimensions["territorial"]:
                raise Problem("Identifique las escalas relacionadas.")
            refs = self.references(db, project, context.get("refs", []))
            complex_relation = dict(statute=statute, rationale=required(context.get("rationale")), scope=dimensions,
                                    refs=refs,
                                    limitations=notes(context.get("limitations", [])),
                                    provenance=dict(actor=actor, mode="simulation" if
                                                    self.has_simulation(db, project, [left, right, *refs])
                                                    else "documented_proposal"))
        link = self.put(db, "links", project, actor, dict(
            kind=kind, left=left, right=right, state="proposed", evidence=evidence, complexity=complex_relation))
        self.audit(db, project, actor, "evidence.linked", link=link["id"])
        if evidence:
            self.audit(db, project, actor, "evidence.relationship_proposed", link=link["id"])
            alert_profiles(self, db, project, actor, "relationship_proposed", link=link)
            if kind in {"contradicts", "questions"}:
                self.audit(db, project, actor, "claim.review_required", claim=right["id"], link=link["id"])
        if kind == "contradicts":
            self.object(db, project, actor, dict(kind="controversy", text="Contraste pendiente de revisión.",
                                               refs=[left, right]))
        if complex_relation and not evidence:
            alert_profiles(self, db, project, actor, "relationship_proposed", link=link)
        return link

    def review_link(self, db, project, actor, ident, data):
        from epistemic import alert_profiles

        link = self.get(db, "links", project, ident)
        if link["version"] != data.get("version") or link["state"] != "proposed":
            raise Problem("La relación cambió o ya fue revisada.", 409)
        action = required(data.get("action"))
        if action not in {"accept", "reject"}:
            raise Problem("Decisión inválida.")
        if action == "accept" and link.get("evidence"):
            from evidence import relationship

            left, right = self.references(db, project, [link["left"], link["right"]])
            relationship(self, db, project, link["evidence"], left, right)
        link.update(state="accepted" if action == "accept" else "rejected",
                    reason=required(data.get("reason")))
        result = self.put(db, "links", project, actor, link, ident, link["version"] + 1)
        self.audit(db, project, actor, "evidence.reviewed", link=ident, action=action)
        if result.get("evidence") or result.get("complexity"):
            alert_profiles(self, db, project, actor, "relationship_reviewed", link=result)
        return result
