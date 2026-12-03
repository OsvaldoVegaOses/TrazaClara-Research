import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from pilot import seed
from orchestrator import ResearchOrchestrator
from research import Problem, Research
from server import create_server

USERS = {"investigadora": "synthetic-test-token-" + "a" * 32,
         "externo": "synthetic-test-token-" + "b" * 32}


class HTTPFixture:
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "research.sqlite3"
        self.research = Research(self.path)
        self.server = create_server(self.research, USERS, 0)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.stop)
        self.project = self.api("/api/projects", {"title": "Proyecto de prueba"})["id"]
        self.base = "/api/projects/" + self.project

    def stop(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def request(self, path, data=None, actor="investigadora"):
        url = f"http://127.0.0.1:{self.server.server_port}" + path
        body = json.dumps(data).encode() if data is not None else None
        return urlopen(Request(url, body, {"Authorization": "Bearer " + USERS[actor]}), timeout=5)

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
        class InvalidAdapter:
            def propose(self, *_):
                return {"requires_human_review": False}

        reflection = self.obj("reflection", "Reflexión de prueba para una salida inválida.")
        orchestrator = ResearchOrchestrator(self.research, InvalidAdapter())
        with self.research.transaction() as db:
            task = orchestrator.enqueue(db, self.project, "investigadora", reflection)
            for expected in ("retry", "retry", "failed"):
                result = orchestrator.run(db, self.project, "investigadora", task["id"], True)
                self.assertEqual(result["state"], expected)
            self.assertEqual(orchestrator.run(db, self.project, "investigadora", task["id"], True), result)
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
        self.server = create_server(self.research, USERS, 0)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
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
        item = self.obj("reflection", "corta")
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


if __name__ == "__main__":
    unittest.main()
