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

    def passage(self, text, origin="publication"):
        with self.research.transaction() as db:
            src = self.research.object(db, self.project, "investigadora", dict(
                kind="source", text="Ficha sintética", bibliography=dict(doi=self.record["doi"])), catalog_metadata=True)
        doc = self.api(self.base + "/documents/manual", dict(source=src, locator="Anexo 3", text=text,
                       text_origin=origin, level="full_text", rights="Prueba local."))
        return self.api(self.base + "/documents/passage", dict(document=doc["id"], version=1,
                        locator="Anexo 3, línea 2", excerpt=text, consulted=True, subjects=[]))

    def form(self, *grounds):
        return dict(self.body, material=dict(self.reading, grounds=list(grounds)))

    def test_repeated_text_and_partial_overlap_are_distinct(self):
        cut = self.record["text"].split(". ")[0]
        duplicate = self.passage(cut.upper().replace(" ", "   "))
        partial = self.passage("Contexto ficticio. " + cut + ". Observación adicional.")
        options = {row["id"]: row for row in self.api(self.path_api)["candidates"]}
        self.assertEqual(options[duplicate["id"]]["origins"], ["rereading"])
        self.assertEqual(options[partial["id"]]["overlap"]["kind"], "partial")
        self.assertIn("same_publication", options[partial["id"]]["origins"])
        for origin in ("later", "same_publication", "prior"):
            self.rejected(400, self.form(dict(self.ground, origin=origin, ref=duplicate, overlap=None)))
        rereading = dict(self.ground, origin="rereading", ref=duplicate)
        extra = dict(self.ground, origin="same_publication", ref=partial)
        self.rejected(400, self.form(extra))
        self.rejected(400, self.form(dict(extra, origin="later", added_context=" ")))
        extra["added_context"] = "Identifica el período."
        self.api(self.path_api, self.form(rereading, extra))
        a, b = self.api(self.path_api)["reviews"][0]["material"]["grounds"]
        self.assertEqual(a["overlap"]["kind"], "contained")
        self.assertEqual(a["locator"], "Anexo 3, línea 2")
        self.assertEqual(b["added_context"], extra["added_context"])
        self.assertEqual(b["overlap"], options[partial["id"]]["overlap"])
        self.assertEqual(b["overlap"]["matches"][0]["sent"], memory.pointer(self.record))

    def test_empirical_reading_needs_a_publication_passage_and_preserves_authorship(self):
        own = self.passage("Mi resumen de la obra.", "researcher_summary")
        passage = self.passage("Pasaje ficticio con un resultado.")
        ground = dict(self.ground, ref=own, origin="interpretation", function="empirical")
        self.rejected(400, self.form(dict(ground, origin="later", function="conceptual")))
        self.rejected(400, self.form(dict(ground, publication=True)))
        self.rejected(400, self.form(dict(ground, support=dict(origin="project", ref=own))))
        question = self.context["request"]["records"][0]
        self.rejected(400, self.form(dict(ground, support=dict(origin="request", ref=question))))
        self.rejected(400, self.form(dict(ground, support=dict(origin="project", ref=self.obj("source", "Libro")))))
        extended = self.passage(self.record["text"] + " Apéndice sintético.")
        support = dict(origin="project", ref=extended)
        self.rejected(400, self.form(dict(ground, support=support)))
        grounds = [dict(ground, support=dict(origin="project", ref=passage)),
                   dict(ground, support=dict(origin="request", ref=self.record)),
                   dict(ground, support=dict(support, added_context="Apéndice identificado."))]
        a, b, c = self.api(self.path_api, self.form(*grounds))["material"]["grounds"]
        self.assertEqual(c["support"]["added_context"], "Apéndice identificado.")
        self.assertEqual((a["text_origin"], a["ref"]["provenance"]), ("researcher_summary", "internal"))
        self.assertEqual(a["support"]["ref"]["provenance"], "external_pending")
        self.assertEqual(a["support"]["ref"]["id"], passage["id"])
        self.assertEqual(b["support"]["locator"], self.record["locator"])

    def test_instructions_cite_exact_request_without_fabricating_a_publication(self):
        self.assertIn("Evita extrapolar causalidad al horizonte vital", self.context["instructions"])
        ground = dict(self.ground, origin="instructions", ref=None, pointer="/otro", request_sha256="inventada")
        self.rejected(400, self.form(dict(ground, function="empirical")))
        self.rejected(400, self.form(dict(ground, ref=self.record)))
        saved = self.api(self.path_api, self.form(ground))["material"]["grounds"][0]
        self.assertEqual(saved["pointer"], "/instructions")
        self.assertEqual(saved["request_sha256"], memory.REQUEST_HASH)
        self.assertIsNone(saved["ref"])

    def test_independent_practice_hides_first_judgment_and_freezes_available_versions(self):
        self.api(self.base + "/members", dict(actor="externo", role="reviewer", reason="Prueba"))
        path = self.path_api + "/pair"
        setup = dict(readers=["investigadora", "externo"])
        for body, actor, expected in [(setup, "externo", 403), (dict(readers=["externo"] * 2), "investigadora", 400)]:
            with self.assertRaises(HTTPError) as err:
                self.api(path, body, actor)
            with err.exception as response:
                self.assertEqual(response.code, expected)
        pair = self.api(path, setup)
        new = self.passage("Material creado tras iniciar el ejercicio.")
        self.rejected(409, self.body)
        form = dict(self.body, pair_id=pair["id"])
        self.rejected(400, form)
        form["elapsed_seconds"] = 57
        self.rejected(400, dict(form, material=dict(self.reading, grounds=[self.gap])))
        late = dict(self.ground, origin="later", ref=new)
        self.rejected(400, dict(form, material=dict(self.reading, grounds=[late])))
        first = self.api(self.path_api, form)
        self.rejected(409, dict(form, version=1))
        other = self.api(self.path_api, actor="externo")
        self.assertTrue(other["pair"]["pending"])
        self.assertFalse(other["reviews"])
        self.assertNotIn(new["id"], [item["id"] for item in other["candidates"]])
        self.assertNotIn(first["interpretation"], str(self.api(self.base, actor="externo")))
        second = self.api(self.path_api, dict(form, interpretation="Discrepancia", elapsed_seconds=65), "externo")
        shared = self.api(self.path_api)
        self.assertFalse(shared["pair"]["pending"])
        self.assertEqual(shared["reviews"], [first, second])
        self.assertEqual([row["elapsed_seconds"] for row in shared["reviews"]], [57, 65])
        reasons = ["new_evidence", "discussion"]
        updated = self.api(self.path_api, dict(self.body, version=1,
                           material=dict(self.body["material"], revision_reasons=reasons)))
        self.assertEqual(updated["material"]["revision_reasons"], reasons)
        self.assertEqual(updated["psychosocial"]["revision_reasons"], [])
        self.assertEqual(self.api(self.path_api, actor="externo")["reviews"][:2], [first, second])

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
