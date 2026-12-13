import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

from pilot import seed
from orchestrator import ProviderResult, ResearchOrchestrator, Simulation
from research import Problem, Research
from server import create_server
from vee001 import EVENT, PROJECT, load_vee001

USERS = {"investigadora": "synthetic-test-token-" + "a" * 32,
         "externo": "synthetic-test-token-" + "b" * 32}


class HTTPFixture:
    adapter = None

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "research.sqlite3"
        self.research = Research(self.path)
        catalog = getattr(self, "catalog_fetch", None)
        options = {"catalog_fetch": catalog} if catalog else {}
        documents = getattr(self, "document_fetch", None)
        if documents:
            options["document_fetch"] = documents
        self.start(**options)
        self.addCleanup(self.stop)
        self.project = self.api("/api/projects", {"title": "Proyecto de prueba"})["id"]
        self.base = "/api/projects/" + self.project

    def start(self, **options):
        self.server = create_server(self.research, USERS, 0, adapter=self.adapter, **options)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def request(self, path, data=None, actor="investigadora"):
        url = f"http://127.0.0.1:{self.server.server_port}" + path
        body = json.dumps(data).encode() if data is not None else None
        headers = {"Authorization": "Bearer " + USERS[actor]} if actor is not None else {}
        return urlopen(Request(url, body, headers), timeout=5)

    def api(self, path, data=None, actor="investigadora"):
        with self.request(path, data, actor) as response:
            return json.load(response)

    def obj(self, kind, text, **data):
        return self.api(self.base + "/objects", dict(kind=kind, text=text, **data))

    def event(self, **data):
        values = dict(title="Propuesta de prueba", types=["AV01"],
                      transformation="Pregunta reformulada", argument="Argumento conceptual.")
        return self.api(self.base + "/events", dict(values, **data))

    def review(self, event, action, **data):
        return self.api(self.base + "/events/" + event["id"] + "/review",
                        dict(action=action, version=event["version"], reason="Motivo registrado.", **data))


class Flow(HTTPFixture, unittest.TestCase):
    def test_manual_document_captures_new_source_in_same_transaction(self):
        path = self.base + "/documents/manual"
        request = dict(source_title="Informe de prueba", level="full_text", text="Contenido de prueba.",
                       locator="Sección 1", rights="Material propio.")
        original_audit = self.research.audit

        def audit(db, project, actor, kind, **details):
            if kind == "document.captured":
                self.assertEqual(len(self.research.rows(db, "objects", project)), 1)
                self.assertEqual(len(self.research.rows(db, "documents", project)), 1)
                raise Problem("Fallo de registro en la prueba.", 503)
            return original_audit(db, project, actor, kind, **details)

        with patch.object(self.research, "audit", side_effect=audit):
            with self.assertRaises(HTTPError) as error:
                self.api(path, request)
            self.assertEqual(error.exception.code, 503)
        before = self.api(self.base)
        self.assertEqual((before["objects"], before["documents"]), ([], []))
        self.assertEqual([row["kind"] for row in before["activity"]], ["project.created"])

        captured = self.api(path, request)
        after = self.api(self.base)
        source = after["objects"][0]
        self.assertEqual((source["text"], source["provenance"]), ("Informe de prueba", "external_pending"))
        self.assertEqual((captured["source"]["id"], captured["source"]["version"]), (source["id"], 1))
        self.assertEqual(captured["origin"], "human_import")
        self.assertNotIn("text", after["documents"][0])
        self.assertEqual(self.api(self.base + "/documents/" + captured["id"])["text"], request["text"])
        existing = dict(request, source={"id": source["id"], "version": 1})
        with self.assertRaises(HTTPError) as error:
            self.api(path, existing)
        self.assertEqual(error.exception.code, 400)
        del existing["source_title"]
        self.assertEqual(self.api(path, existing), dict(captured, duplicate=True))
        self.assertEqual(len(self.api(self.base)["objects"]), 1)

    def test_creation_request_is_atomic_and_scoped(self):
        key = str(uuid4())
        collection = "/api/projects"
        for kind, path, fields in (
            ("project", collection, {"title": "Mismo título"}),
            ("question", self.base + "/objects", {"kind": "question", "text": "Misma pregunta"}),
            ("memo", self.base + "/objects", {"kind": "memo", "text": "Mismo memo"}),
        ):
            with self.subTest(kind=kind):
                request = dict(fields, request_id=key if kind != "memo" else str(uuid4()))
                with ThreadPoolExecutor(max_workers=2) as pool:
                    results = list(pool.map(lambda _: self.api(path, request), range(2)))
                self.assertEqual(results[0], results[1])
                original = results[0]
                different = dict(request, **({"title": "Otro título"} if kind == "project" else {"text": "Otro texto"}))
                with self.assertRaises(HTTPError) as conflict:
                    self.api(path, different)
                self.assertEqual(conflict.exception.code, 409)
                self.assertNotEqual(self.api(path, dict(fields, request_id=str(uuid4())))["id"], original["id"])
                project = f"{collection}/{original['id']}" if kind == "project" else self.base
                activities = self.api(project)["activity"]
                records = [item for item in activities
                           if (item["kind"] == "project.created" if kind == "project" else item.get("subject") == original["id"])]
                self.assertEqual(len(records), 1)
        other = self.api(collection, dict(title="Mismo título", request_id=key), actor="externo")
        self.assertNotEqual(other["id"], self.api(collection, dict(title="Mismo título", request_id=key))["id"])
        other_object = self.api(f"{collection}/{other['id']}/objects",
                                dict(kind="question", text="Misma pregunta", request_id=key), actor="externo")
        self.assertEqual(other_object["project"], other["id"])

    def test_create_project_authentication_isolation_and_restart(self):
        collection = "/api/projects"
        self.assertEqual(self.api(collection, actor="externo"), [])
        request = {"title": " Territorio y expectativas ", "subtitle": " Agenda de trabajo "}
        for data in (None, request):
            with self.subTest(method="GET" if data is None else "POST"):
                with self.assertRaises(HTTPError) as error:
                    self.api(collection, data, actor=None)
                self.assertEqual(error.exception.code, 401)
        for name in ("", "  "):
            with self.assertRaises(HTTPError) as error:
                self.api(collection, {"title": name}, actor="externo")
            self.assertEqual(error.exception.code, 400)
        self.assertEqual(self.api(collection, actor="externo"), [])
        original = self.api(self.base)
        with self.request(collection, request, actor="externo") as response:
            self.assertEqual(response.status, 200)
            created = json.load(response)
        self.assertEqual((created["title"], created["subtitle"], created["actor"], created["version"]),
                         ("Territorio y expectativas", "Agenda de trabajo", "externo", 1))
        detail = f"{collection}/{created['id']}"

        def verify():
            self.assertEqual(self.api(collection, actor="externo"), [created])
            result = self.api(detail, actor="externo")
            self.assertEqual(result["project"], created)
            self.assertEqual(result["role"], "owner")
            self.assertEqual(result["objects"], [])
            self.assertEqual([(row["kind"], row["actor"]) for row in result["activity"]],
                             [("project.created", "externo")])
            self.assertEqual(self.api(collection), [original["project"]])
            self.assertEqual(self.api(self.base), original)
            for actor, path in (("externo", self.base), ("investigadora", detail)):
                with self.assertRaises(HTTPError) as error:
                    self.api(path, actor=actor)
                self.assertEqual(error.exception.code, 404)

        verify()
        self.stop()
        self.research = Research(self.path)
        self.start()
        verify()

    def test_create_project_rolls_back_project_and_owner_together(self):
        inserted = []

        def fail_audit(db, project, actor, kind):
            inserted.append(project)
            self.assertEqual(kind, "project.created")
            self.assertEqual(self.research.get(db, "projects", project, project)["actor"], actor)
            self.assertEqual(self.research.access(db, project, actor), "owner")
            raise Problem("Fallo de auditoría en la prueba.", 503)

        with patch.object(self.research, "audit", side_effect=fail_audit):
            with self.assertRaises(HTTPError) as error:
                self.api("/api/projects", {"title": "Creación interrumpida"}, actor="externo")
            self.assertEqual(error.exception.code, 503)

        self.assertEqual(len(inserted), 1)
        self.assertEqual(self.api("/api/projects", actor="externo"), [])
        with self.research.transaction(write=False) as db:
            self.assertEqual(self.research.rows(db, "projects", inserted[0]), [])
            self.assertIsNone(db.execute("SELECT role FROM members WHERE project=?", inserted).fetchone())
            self.assertEqual(self.research.rows(db, "activity", inserted[0]), [])

    def test_public_bibliographic_pilot_idempotent_and_pending(self):
        event = load_vee001(self.research, "investigadora")
        self.assertEqual(event, load_vee001(self.research, "investigadora"))
        project = self.api("/api/projects/" + PROJECT)
        refs = [ref for ref in event["refs"] if ref["kind"] == "fragment"]
        self.assertEqual((event["id"], event["state"], event["origin"]), (EVENT, "proposed", "bibliographic_pilot"))
        self.assertEqual(len(refs), 3)
        self.assertTrue(all(ref["provenance"] == "external_verified" and not ref["simulation"] for ref in refs))
        self.assertEqual(len(project["links"]), 3)
        self.assertFalse(any(row.get("event") == EVENT for row in project["decisions"]))
        self.assertEqual(event["counterevidence"], [])
        self.assertEqual(event["operation"]["concept_relation"], "refines")
        self.assertEqual(event["operation"]["baseline"], {"event": "KE-002", "version": 1})
        jensen = event["operation"]["readings"][-1]
        self.assertIn("pp. 539–540", jensen["passage"]["locator"])
        self.assertEqual(jensen["relationship"]["kind"], "contextualizes")
        self.assertEqual(len(project["triangulations"]), 1)
        operations = [row for row in project["operations"] if row.get("prepared_by") == "agent:codex"]
        self.assertEqual(len(operations), 1)
        self.assertEqual(operations[0]["id"], event["operation"]["proposed_operation"]["id"])
        with self.assertRaises(HTTPError) as error:
            self.api(f"/api/projects/{PROJECT}", actor="externo")
        self.assertEqual(error.exception.code, 404)
        base = f"/api/projects/{PROJECT}"
        baseline = next(row for row in project["events"] if row["id"] == "KE-002")
        incorporated = self.api(base + "/events/KE-002/review", dict(
            action="accept", version=baseline["version"], reason="Concepto de prueba."))
        adapted = load_vee001(self.research, "investigadora")
        self.assertEqual(adapted["target"]["id"], incorporated["after"]["id"])
        self.assertEqual(adapted["operation"]["baseline"], event["operation"]["baseline"])
        self.assertEqual(adapted["state"], "proposed")

    def test_concurrent_decisions_have_one_authorized_result(self):
        concept = self.obj("concept", "Estado anterior")
        event = self.event(target=concept)

        def decide():
            try:
                return self.review(event, "accept")["state"]
            except HTTPError as error:
                return error.code

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(lambda _: decide(), range(2)))
        self.assertCountEqual(outcomes, ["incorporated", 409])
        state = self.api(self.base)
        self.assertEqual([o["version"] for o in state["objects"] if o["id"] == concept["id"]], [1, 2])
        self.assertEqual(len(state["decisions"]), 1)

    def test_invalid_agent_output_retries_and_stops(self):
        class InvalidAdapter(Simulation):
            def propose(self, *_):
                return {"requires_human_review": False}

        reflection = self.obj("reflection", "Reflexión de prueba para una salida inválida.")
        orchestrator = ResearchOrchestrator(self.research, InvalidAdapter())
        with self.research.transaction() as db:
            task = orchestrator.enqueue(db, self.project, "investigadora", reflection)
        for expected in ("retry", "retry", "failed"):
            result = orchestrator.run(self.project, "investigadora", task["id"], True)
            self.assertEqual(result["state"], expected)
        self.assertEqual(orchestrator.run(self.project, "investigadora", task["id"], True), result)
        with self.research.transaction(write=False) as db:
            self.assertEqual(self.research.rows(db, "events", self.project), [])
            self.assertEqual(self.research.rows(db, "runs", self.project), [])

    def test_vertical_http_and_restart(self):
        with self.request("/") as response:
            self.assertIn(b"TrazaClara Research", response.read())
        with self.request("/app.js") as response:
            self.assertIn(b"Guardar decisi", response.read())
        q = self.obj("question", "¿Qué esperamos explicar?")
        reflection = self.obj("reflection", "Reflexión de prueba sobre las expectativas.", refs=[q])
        self.assertTrue(any(task["subject"] == reflection["id"] and task["state"] == "queued"
                            for task in self.api(self.base)["tasks"]))
        route = self.base + "/objects/" + reflection["id"] + "/queue"
        task = self.api(route, {})
        self.assertEqual(task, self.api(route, {}))
        route = self.base + "/tasks/" + task["id"] + "/run"
        run = self.api(route, {"propose": True})
        self.assertEqual(run, self.api(route, {"propose": True}))
        self.assertEqual(run["mode"], "simulation")
        self.assertEqual(run["source_refs"][0]["provenance"], "internal")
        self.assertTrue(run["requires_human_review"])
        state = self.api(self.base)
        self.assertEqual(len(state["events"]), 1)
        self.assertEqual(state["events"][0]["state"], "proposed")
        self.assertEqual(len(state["objects"]), 2)
        event = state["events"][0]
        with self.research.transaction() as db:
            with self.assertRaises(Problem) as error:
                self.research.review(db, self.project, "agent:analyst", event["id"], {}, human=False)
            self.assertEqual(error.exception.status, 403)
        incorporated = self.review(event, "accept")
        self.assertEqual(incorporated["after"]["proposed_origin"], "simulation")
        claim = self.obj("claim", "Afirmación exploratoria en la prueba.")
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/links", dict(kind="supports", left=incorporated["after"], right=claim,
                evidence=dict(functions=["corroborative"], basis=["empirical"], method="Registro",
                              scope="Prueba", justification="Intento de uso indebido.")))
        self.assertEqual(error.exception.code, 400)
        with self.assertRaises(HTTPError) as error:
            self.review(event, "accept")
        self.assertEqual(error.exception.code, 409)
        with self.assertRaises(HTTPError) as error:
            self.api(self.base, actor="externo")
        self.assertEqual(error.exception.code, 404)
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/objects", {"kind": "question", "text": "Aislado"}, actor="externo")
        self.assertEqual(error.exception.code, 404)
        self.stop()
        self.research = Research(self.path)
        self.start()
        self.assertEqual(self.api(self.base)["events"][-1], incorporated)

    def test_source_contradiction_and_versioned_incorporation(self):
        source = self.obj("source", "Registro bibliográfico de prueba, no verificado.")
        self.assertEqual((source["state"], source["provenance"]), ("original", "external_pending"))
        fragment = self.obj("fragment", "Fragmento sintético para probar procedencia.", refs=[source])
        question = self.obj("question", "Pregunta anterior")
        event = self.event(refs=[fragment], target=question)
        result = self.review(event, "accept")
        self.assertEqual(result["before"]["text"], "Pregunta anterior")
        self.assertEqual(result["after"]["version"], 2)
        self.assertEqual(result["after"]["id"], question["id"])
        self.obj("source", "Corrección del registro", id=source["id"], version=1)
        self.api(self.base + "/links", dict(kind="contradicts", left=source, right=fragment))
        state = self.api(self.base)
        self.assertTrue(any(entry["kind"] == "review.alert" for entry in state["activity"]))
        self.assertTrue(any(item["kind"] == "controversy" for item in state["objects"]))
        self.assertEqual(state["events"][-1], result)
        self.assertTrue(any(item == source for item in state["objects"]))

    def test_review_reformulation_and_abstention(self):
        event = self.review(self.event(), "reformulate")
        event = self.review(event, "resubmit", transformation="Nueva versión", argument="Razón revisada")
        self.assertEqual(self.review(event, "reject")["state"], "rejected")
        item = self.obj("question", "corta")
        task = self.api(self.base + "/objects/" + item["id"] + "/queue", {})
        self.assertEqual(task["state"], "abstained")

    def test_pilot_is_idempotent_and_exploratory(self):
        seed(self.research, "investigadora")
        seed(self.research, "investigadora")
        data = self.api("/api/projects/piloto-futuro-restringido")
        self.assertEqual([e["id"] for e in data["events"]], ["KE-001", "KE-002"])
        self.assertTrue(all(e["state"] == "proposed" for e in data["events"]))
        self.assertEqual(len(data["objects"]), 9)
        self.assertEqual(len({o["id"] for o in data["operations"]}), 4)


class SlowAdapter(Simulation):
    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
        self.calls = 0

    def propose(self, *args):
        self.calls += 1
        self.entered.set()
        if not self.release.wait(10):
            raise RuntimeError("La prueba no liberó el adaptador.")
        return super().propose(*args)


class Execution(HTTPFixture, unittest.TestCase):
    def setUp(self):
        self.adapter = SlowAdapter()
        super().setUp()

    def test_external_call_does_not_block_http_and_duplicate_is_fenced(self):
        item = self.obj("reflection", "¿Quién puede fracasar?")
        task = self.api(self.base + "/objects/" + item["id"] + "/queue", {})
        self.assertEqual(task["state"], "queued")
        route = self.base + "/tasks/" + task["id"] + "/run"
        with ThreadPoolExecutor(max_workers=1) as workers:
            first = workers.submit(self.api, route, {"propose": True})
            try:
                self.assertTrue(self.adapter.entered.wait(4))
                self.assertEqual(self.api(route, {"propose": True})["state"], "running")
                self.assertEqual(self.api(self.base)["project"]["id"], self.project)
                self.obj("question", "Una escritura en paralelo")
            finally:
                self.adapter.release.set()
            run = first.result(timeout=5)
        self.assertEqual(self.api(route, {"propose": True}), run)
        self.assertEqual(self.adapter.calls, 1)
        self.assertEqual(len(self.api(self.base)["events"]), 1)

    def test_reservation_recovery_and_late_result(self):
        o = ResearchOrchestrator(self.research)
        item = self.obj("reflection", "Reflexión de recuperación")
        ident = item["id"] + "-1"
        o.lease = timedelta(seconds=-1)
        with self.research.transaction() as db:
            expired, _ = o.reserve(db, self.project, "investigadora", ident, True)
        restored = ResearchOrchestrator(Research(self.path))
        run = restored.run(self.project, "investigadora", ident, False)
        self.assertEqual(len(run["events"]), 1)
        with self.research.transaction() as db:
            late = restored.finish(db, self.project, "investigadora", ident,
                                   expired["reservation"]["run_id"], None, "provider_error")
        self.assertEqual(late, run)
        self.assertEqual(len(self.api(self.base)["runs"]), 1)

    def test_real_metadata_and_no_automatic_replay_after_ambiguous_interruption(self):
        class FixtureAdapter(Simulation):
            mode = "real"
            provider = "fixture"
            model = "fixture-model"

            def propose(self, *args):
                return ProviderResult(super().propose(*args), usage={"input_tokens": 12}, cost=None)

        o = ResearchOrchestrator(self.research, FixtureAdapter())
        item = self.obj("reflection", "Reflexión para metadatos del adaptador")
        run = o.run(self.project, "investigadora", item["id"] + "-1", True)
        self.assertEqual((run["mode"], run["provider"], run["contract_version"]), ("real", "fixture", 1))
        self.assertEqual(run["usage"], {"input_tokens": 12})
        self.assertIsNone(run["cost"])
        item = self.obj("reflection", "Reflexión para una interrupción incierta")
        ident = item["id"] + "-1"
        o.lease = timedelta(seconds=-1)
        with self.research.transaction() as db:
            o.reserve(db, self.project, "investigadora", ident, True)
        result = o.run(self.project, "investigadora", ident, True)
        self.assertEqual((result["state"], result["attempts"]), ("review_required", 1))
        self.assertEqual(len(self.api(self.base)["runs"]), 1)


if __name__ == "__main__":
    unittest.main()
