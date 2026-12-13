import io
import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from urllib.error import HTTPError

from documents import Documents
from openai_transport import ENDPOINT, MODEL, MODEL_VERSION, PROJECT, PROVIDER, OpenAIResponses
from provider import Grant, GuardedProvider, digest, encode
from test_at003 import justification
from test_flow import HTTPFixture


class Response(io.BytesIO):
    headers = {"apim-request-id": "req_local_fixture"}


class TCE002(HTTPFixture, unittest.TestCase):
    def setUp(self):
        now = datetime.now(timezone.utc)
        self.tariff = dict(verified_at=(now - timedelta(minutes=1)).isoformat(),
                           expires=(now + timedelta(minutes=5)).isoformat(),
                           usd_per_million_input="2", usd_per_million_output="10")
        self.calls = []
        self.reply = "valid"
        self.transport = OpenAIResponses(self.tariff, open_request=self.respond)
        self.adapter = GuardedProvider(PROVIDER, MODEL, self.transport, [])
        super().setUp()
        with self.research.transaction() as db:
            self.research.project(db, "investigadora", "El futuro restringido", ident=PROJECT)
        self.base = "/api/projects/" + PROJECT
        self.question = self.obj("question", "¿Cambian las expectativas y oportunidades efectivas?")
        self.api(self.base + "/charter", dict(
            purpose="Prueba local de OP01", questions=[self.question], epistemology="Interpretativa",
            methodology="La política interna nunca sale", scope="Público", ethics="No compartir entrevistas",
            review="Humana", reason="Prueba", policy=dict(
                level="AU1", real_budget=dict(currency="USD", project_micros=200_000, cycle_micros=100_000))))
        self.passage = self.capture("10.1017/gmh.2023.4", "PMC10579689", "El monto y la duración pueden importar.")
        self.second = self.capture("10.1371/journal.pone.0281283", "PMC9946251", "Los efectos estimados son heterogéneos.")
        self.data = dict(subject=self.question, inputs=[self.passage, self.second], objective="Delimitar los mecanismos")

    def capture(self, doi, pmcid, excerpt):
        source = self.obj("source", pmcid, verification="PMCID y versión de la publicación confirmados para la prueba.")
        with self.research.transaction() as db:
            documents = Documents(self.research)
            document = documents.capture(db, PROJECT, "investigadora", source, dict(
                origin="pubmed_central", identity="registered_pmcid", level="full_text", text=excerpt,
                locator=pmcid, doi=doi, publication_version=pmcid + ".1", license="https://creativecommons.org/licenses/by/4.0/"))
            return documents.passage(db, PROJECT, "investigadora", dict(
                document=document["id"], version=1, excerpt=excerpt, locator="Results, párr. 1",
                subjects=[self.question], consulted=True))

    def preview(self):
        return self.api(self.base + "/cognitive/preview", self.data)

    def authorize(self, preview, ident="single-use", **overrides):
        options = dict(id=ident, project=PROJECT, owner="investigadora", provider=PROVIDER, model=MODEL,
                       operation="OP01", context_digest=preview["digest"], currency="USD", max_cost_micros=100_000,
                       max_input_tokens=6000, max_output_tokens=4000, expires=self.tariff["expires"], charter_version=1)
        self.adapter.grants[ident] = Grant(**dict(options, **overrides))

    def respond(self, request, *, timeout):
        self.calls.append((request.data, request.full_url, timeout, request.get_header("X-client-request-id"),
                           request.get_header("Api-key"), request.get_header("Authorization")))
        if self.reply == "timeout":
            raise TimeoutError
        wire = json.loads(request.data)
        refs = [dict(id=item["id"], version=item["version"]) for item in json.loads(wire["input"])["records"]]
        if self.reply == "bad_ref":
            refs.append(dict(id=self.question["id"], version=2))
        output = dict(operation="OP01", outcome=justification("no_substantive_change", refs),
                      source_refs=refs, proposed_objects=[], proposed_relationships=[], proposed_knowledge_events=[],
                      counterevidence=[], uncertainties=[], limitations=[], alternatives=[], recommended_next_actions=[],
                      requires_human_review=True)
        if self.reply == "advance":
            output["outcome"]["state"] = "advance"
            output["proposed_knowledge_events"] = [dict(
                title="Propuesta de prueba", transformation="Una pregunta delimitada", kind="memo", types=["AV01"],
                argument="Justificación de la prueba de transporte", refs=refs, counterevidence=[], limitations=[])]
        response_models = {
            "other": "gpt-6.2-astra",
            "versioned": f"{MODEL}-{MODEL_VERSION}",
            "wrong_version": f"{MODEL}-2026-11-18",
        }
        return Response(encode(dict(id="resp_local_fixture", model=response_models.get(self.reply, MODEL),
            service_tier="default", status="completed", usage=dict(input_tokens=800, output_tokens=300,
                total_tokens=1100, input_tokens_details={"cached_tokens": 0, "cache_write_tokens": 0},
                output_tokens_details={"reasoning_tokens": 250}),
            output=[dict(type="message", role="assistant", content=[dict(type="output_text", text=json.dumps(output))])])))

    def invoke(self, ident="single-use"):
        task = self.api(self.base + "/cognitive", dict(self.data, grant=ident))
        route = self.base + f"/tasks/{task['id']}/run"
        with patch.dict(os.environ, {"OPENAI_API_KEY": "only-a-local-fixture"}):
            return self.api(route, dict(propose=True)), route

    def denied(self, route, payload, code):
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + route, payload)
        self.assertEqual(error.exception.code, code)

    def test_exact_wire_receipt_and_scientific_review(self):
        preview = self.preview()
        body = preview["canonical_json"].encode()
        self.assertEqual(preview["digest"], digest(body))
        self.assertLess(preview["input_token_bound"], 6000)
        wire = preview["payload"]
        self.assertEqual((wire["model"], wire["max_output_tokens"], wire["reasoning"]["effort"]), (MODEL, 4000, "medium"))
        self.assertEqual((wire["tools"], wire["store"], wire["background"]), ([], False, False))
        self.assertNotIn("política interna", preview["canonical_json"])
        self.assertEqual([item["role"] for item in json.loads(wire["input"])["records"][1:]],
                         ["marco conceptual", "resultado empírico"])
        self.assertEqual(self.calls, [])
        self.authorize(preview)
        run, route = self.invoke()
        self.assertEqual(self.calls, [(body, ENDPOINT, 180, run["run_id"], "only-a-local-fixture", None)])
        self.assertEqual(self.api(route, dict(propose=True)), run)
        self.assertEqual((run["mode"], run["outcome"]["state"], run["events"]), ("real", "no_substantive_change", []))
        self.assertEqual(run["request_provenance"]["digest"], preview["digest"])
        self.assertEqual(run["metering"]["cost_micros"], 4600)
        self.assertEqual(run["metering"]["response"]["response_id"], "resp_local_fixture")
        self.assertEqual(run["metering"]["response"]["request_id"], "req_local_fixture")
        self.assertEqual(run["execution_origin"], "transport_test")
        self.assertFalse(any(item["kind"] == "run" for item in self.api(self.base + "/review")))

    def test_transport_fixture_cannot_create_or_accredit_a_scientific_result(self):
        self.authorize(self.preview())
        self.reply = "advance"
        run, _ = self.invoke()
        self.assertEqual(run["outcome"]["state"], "advance")
        self.assertEqual(run["execution_origin"], "transport_test")
        self.assertEqual(self.api(self.base)["events"], [])
        self.denied(f"/runs/{run['id']}/review", {
            "version": run["version"], "decision": "accept_result", "adequacy": "adequate",
            "reasons": "Debe seguir siendo una prueba local.",
        }, 409)

    def test_adaptive_plan_cannot_accredit_a_transport_fixture(self):
        self.authorize(self.preview())
        cycle = self.api(self.base + "/cycles", dict(trigger=self.question))
        root = f"/cycles/{cycle['id']}"
        cycle = self.api(self.base + root + "/assess", dict(
            version=cycle["version"], question=self.question["id"], passages=self.data["inputs"], purpose=self.data["objective"]))
        cycle = self.api(self.base + root + "/prepare", dict(
            version=cycle["version"], operation="OP01", mode="real", reason="Prueba del plan", grant="single-use"))
        with patch.dict(os.environ, {"OPENAI_API_KEY": "only-a-local-fixture"}):
            self.api(self.base + f"/tasks/{cycle['task']}/run", dict(propose=True))
        current = self.api(self.base)["cycles"][-1]
        self.assertEqual(current["history"][-1]["outcome"]["execution_origin"], "transport_test")
        self.denied(root + "/evaluate", dict(version=current["version"], decision="accept_result",
                                             adequacy="adequate", reasons="Prueba de cercado de procedencia."), 409)

    def test_context_approval_and_tariff_are_enforced_before_submission(self):
        preview = self.preview()
        self.denied("/cognitive", self.data, 403)
        self.authorize(preview)
        self.denied("/cognitive", dict(self.data, grant="single-use", objective="Objetivo alterado"), 403)
        inp = list(reversed(self.data["inputs"]))
        self.denied("/cognitive", dict(self.data, grant="single-use", inputs=inp), 403)
        fake = self.obj("fragment", "Una cita genérica", refs=[self.obj("source", "Fuente sin consulta")])
        self.denied("/cognitive/preview", dict(self.data, inputs=[fake]), 403)
        self.denied("/cognitive/preview", dict(self.data, framework=["Texto privado"]), 403)
        self.authorize(preview, max_cost_micros=50_000)
        self.denied("/cognitive", dict(self.data, grant="single-use"), 409)
        self.transport.tariff_record = None
        self.authorize(preview)
        self.denied("/cognitive", dict(self.data, grant="single-use"), 403)
        self.assertEqual(self.calls, [])

    def test_uncertain_execution_has_no_automatic_retry(self):
        self.authorize(self.preview())
        self.reply = "timeout"
        task, route = self.invoke()
        self.assertEqual((task["state"], task["error"]), ("review_required", "uncertain_delivery"))
        self.assertEqual(self.api(route, dict(propose=True)), task)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.api(self.base)["events"], [])

    def test_out_of_scope_output_is_rejected_with_metering(self):
        self.authorize(self.preview())
        self.reply = "bad_ref"
        task, _ = self.invoke()
        self.assertEqual((task["state"], task["error"]), ("review_required", "invalid_output"))
        self.assertEqual(task["metering"]["cost_micros"], 4600)
        self.assertEqual(self.api(self.base)["events"], [])

    def test_model_substitution_is_rejected(self):
        self.authorize(self.preview())
        self.reply = "other"
        task, _ = self.invoke()
        self.assertEqual((task["state"], task["error"]), ("review_required", "model_mismatch"))
        self.assertIsNone(task["metering"]["cost_micros"])
        self.assertEqual(self.api(self.base)["events"], [])

    def test_exact_versioned_model_id_is_accepted_and_costed(self):
        self.authorize(self.preview())
        self.reply = "versioned"
        task, _ = self.invoke()
        self.assertEqual(task["metering"]["response"]["model"], f"{MODEL}-{MODEL_VERSION}")
        self.assertEqual(task["metering"]["response"]["state"], "structured_output")
        self.assertEqual(task["metering"]["cost_micros"], 4600)
        self.assertEqual(self.api(self.base)["events"], [])

    def test_unapproved_model_version_is_rejected(self):
        self.authorize(self.preview())
        self.reply = "wrong_version"
        task, _ = self.invoke()
        self.assertEqual((task["state"], task["error"]), ("review_required", "model_mismatch"))
        self.assertIsNone(task["metering"]["cost_micros"])
        self.assertEqual(self.api(self.base)["events"], [])
