import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from urllib.error import HTTPError

import memory_review as memory
from test_flow import HTTPFixture


class MemoryReview(HTTPFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.path_api = self.base + "/memory/op01"
        self.context = self.api(self.path_api)
        self.record = self.context["request"]["records"][1]
        self.gap = dict(origin="missing", function="gap", identified="2026-12-06",
                        explanation="Falta medir la mediación.")
        self.ground = dict(origin="request", function="conceptual", identified="2026-12-06",
                           ref=self.record, explanation="Distingue frecuencia y monto.")
        self.reading = dict(judgment="Juicio de prueba", objection="Falta seguimiento",
                            reason="Motivo inicial", next_action="Buscar mediciones")
        self.body = dict(version=0, sha256=self.context["anchor"]["sha256"],
                         interpretation="Interpretación ficticia",
                         material=dict(self.reading, grounds=[self.ground]),
                         psychosocial=dict(self.reading, grounds=[self.gap]))

    def rejected(self, code, body=None, actor="investigadora"):
        with self.assertRaises(HTTPError) as caught:
            self.api(self.path_api, body, actor)
        with caught.exception as response:
            self.assertEqual(response.code, code, response.read())

    def test_archive_is_checked_on_read_and_write(self):
        anchor = self.context["anchor"]
        self.assertEqual((anchor["start"], anchor["end"]), (0, 112))
        self.assertEqual(anchor["text"], memory.SENTENCE)
        self.assertEqual(self.context["hypothesis"]["text"][:112], anchor["text"])
        self.assertEqual(len(self.context["request"]["records"]), 3)
        self.rejected(409, dict(self.body, sha256="distinta"))
        for name in ("OUTPUT_HASH", "REQUEST_HASH", "SENTENCE"):
            with patch.object(memory, name, "dato cambiado"):
                self.rejected(409)
                self.rejected(409, self.body)
        self.assertEqual(self.api(self.path_api)["reviews"], [])

    def test_separate_reviewers_immutable_versions_and_permissions(self):
        self.rejected(404, actor="externo")
        for role in ("researcher", "reviewer"):
            self.api(self.base + "/members", dict(actor="externo", role=role, reason="Prueba"))
            if role == "researcher":
                self.rejected(403, actor="externo")
                self.rejected(403, self.body, "externo")
        before = self.api(self.base)
        first = self.api(self.path_api, dict(self.body, actor="externo", date="falsa", anchor={}))
        self.assertEqual(first["actor"], "investigadora")
        self.assertNotEqual(first["date"], "falsa")
        self.assertEqual(first["anchor"], self.context["anchor"])
        other = self.api(self.path_api, dict(self.body, interpretation="Lectura distinta"), "externo")
        self.assertNotEqual(first["id"], other["id"])
        self.assertEqual(other["version"], 1)
        self.rejected(409, self.body)
        second = self.api(self.path_api, dict(self.body, version=1,
                          material=dict(self.body["material"], judgment="Reformulación", previous_judgment="falso")))
        self.assertEqual((second["id"], second["version"]), (first["id"], 2))
        self.assertEqual(second["material"]["previous_judgment"], first["material"]["judgment"])
        self.assertEqual(self.api(self.path_api, actor="externo")["reviews"], [first, other, second])
        after = self.api(self.base)
        for key in ("objects", "links", "decisions", "runs", "tasks", "events", "cycles", "review_queue"):
            self.assertEqual(before[key], after[key])
        self.assertEqual([a["kind"] for a in after["activity"][len(before["activity"]):]], ["memory.reviewed"] * 3)

    def test_same_base_concurrent_writes(self):
        def submit(_):
            try:
                return self.api(self.path_api, self.body)["version"]
            except HTTPError as error:
                with error:
                    return error.code
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(submit, range(2))), [1, 409])
        self.assertEqual(len(self.api(self.path_api)["reviews"]), 1)

    def test_validate_grounds_and_isolate_versions(self):
        obj = self.obj("memo", "Memoria de prueba")
        source = self.obj("source", "Literatura de prueba")
        elsewhere = self.api("/api/projects", dict(title="Otro proyecto"))
        foreign = self.api("/api/projects/" + elsewhere["id"] + "/objects", dict(kind="memo", text="Otro memo"))
        self.rejected(400, dict(self.body, psychosocial=None))
        for code, updates in [
            (400, dict(origin="prior", ref=obj)), (400, dict(origin="same_publication", ref=obj)),
            (400, dict(origin="later", ref=obj)),
            (400, dict(origin="later", ref=source, identified="2026-12-01")),
            (400, dict(origin="later")), (400, dict(origin="missing", ref=None)),
            (400, dict(ref=obj)), (400, dict(ref=dict(self.record, version=True))),
            (400, dict(identified="2026-02-30")), (400, dict(identified="2999-01-01")),
            (400, dict(function="automatic")), (404, dict(origin="later", ref=foreign)),
            (404, dict(origin="later", ref=dict(obj, version=5))),
        ]:
            with self.subTest(updates=updates):
                self.rejected(code, dict(self.body, material=dict(self.reading, grounds=[dict(self.ground, **updates)])))
        self.assertFalse(self.api(self.path_api)["reviews"])

    def test_preserves_historical_provenance_and_simulation(self):
        with self.research.transaction() as db:
            def put(table, **fields):
                return self.research.put(db, table, self.project, "investigadora", fields)

            row = put("objects", kind="source", text="Fuente", refs=[], provenance="external_pending")
            source = dict(id=row["id"], version=row["version"])
            doc = put("documents", source=source, doi=self.record["doi"], origin="pubmed_central")
            passage = put("objects", kind="fragment", text="Otra sección", refs=[source], provenance="external_verified",
                          documentary=dict(document=doc["id"], version=1, consulted_by="investigadora"))
            with patch("research.now", return_value="2026-12-01T12:00:00+00:00"):
                prior = put("objects", kind="memo", text="Simulación", refs=[], provenance="internal",
                            proposed_origin="simulation")
        entries = [dict(self.ground, origin="same_publication", ref=passage, function="dependency"),
                   dict(self.ground, origin="prior", ref=prior, function="counterevidence")]
        result = self.api(self.path_api, dict(self.body, material=dict(self.reading, grounds=entries)))
        first, second = result["material"]["grounds"]
        self.assertEqual(first["ref"]["provenance"], "external_pending")
        self.assertTrue(second["ref"]["simulation"])

    def test_migration_from_seven_preserves_project(self):
        self.stop()
        try:
            with self.research.transaction() as db:
                db.execute("DROP TABLE memory_reviews")
                db.execute("PRAGMA user_version=7")
                before = self.research.rows(db, "projects")
            self.research = type(self.research)(self.path)
            with self.research.transaction(write=False) as db:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 8)
                self.assertEqual(self.research.rows(db, "projects"), before)
                self.assertEqual(self.research.rows(db, "memory_reviews"), [])
        finally:
            self.start()
