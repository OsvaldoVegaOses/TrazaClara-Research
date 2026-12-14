import io
import json
import os
import random
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from adaptive import Adaptive
from experimental import (EXPERIMENT, ExperimentBudget, ExperimentalExecution, ExperimentalResponses,
                          FrozenProfiles, InputCheck, load_execution_config)
from experimental_review import CRITERIA
from openai_transport import MODEL, MODEL_VERSION, PROJECT, PROVIDER, OpenAIResponses
from provider import Grant, GuardedProvider, digest, encode
from research import Research
from server import create_server
from test_at003 import justification
from test_flow import HTTPFixture, USERS

OWNER = "investigadora"
REVIEWER = "externo"


class Response(io.BytesIO):
    headers = {"apim-request-id": "local-request"}


class LRC001(HTTPFixture, unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.research = Research(Path(temp.name) / "research.sqlite3")
        self.profiles = FrozenProfiles()
        self.calls = []
        self.received = threading.Event()
        self.release = threading.Event()
        self.reply = "advance"
        self.usage = dict(input_tokens=800, output_tokens=300, total_tokens=1100,
                          input_tokens_details={"cached_tokens": 0, "cache_write_tokens": 0},
                          output_tokens_details={"reasoning_tokens": 250})
        now = datetime.now(timezone.utc)
        self.expires = (now + timedelta(minutes=15)).isoformat()
        tariff = dict(verified_at=(now - timedelta(minutes=1)).isoformat(), expires=self.expires,
                      usd_per_million_input="2.20", usd_per_million_output="11.00")
        checks = {digest(body): InputCheck(1000, "compatible_tokenizer_bound", "fixture", "test", self.expires)
                  for body in self.profiles.bodies.values()}
        self.transport = ExperimentalResponses(self.profiles, tariff, checks, open_request=self.respond)
        self.grants = [Grant(
            id=f"local-{slot}", project=PROJECT, owner=OWNER, provider=PROVIDER, model=MODEL, operation="OP01",
            context_digest=planned["request_sha256"], currency="USD", max_cost_micros=100_000,
            max_input_tokens=6000, max_output_tokens=4000, expires=self.expires, charter_version=1,
            experiment=self.profiles.binding(slot)) for slot, planned in self.profiles.slots.items()]
        adapter = GuardedProvider(PROVIDER, MODEL, self.transport, self.grants)
        normal = OpenAIResponses(tariff, open_request=self.respond)
        self.calibration = GuardedProvider(PROVIDER, MODEL, normal, self.grants)
        budget = ExperimentBudget(OWNER, "local-budget-fixture", "local-tariff-fixture", self.expires, 600_000)
        self.execution = ExperimentalExecution(self.research, adapter, budget)
        environment = patch.dict(os.environ, {"OPENAI_API_KEY": "local-only-fixture"})
        environment.start()
        self.addCleanup(environment.stop)
        self.load_context()
        self.base = f"/api/projects/{PROJECT}"
        self.route = self.base + f"/experiments/{EXPERIMENT}"
        self.server = create_server(self.research, USERS, 0, adapter=self.calibration, experiment=self.execution)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.stop)

    def load_context(self):
        r = self.research
        records = self.profiles.common_material()["records"]
        question, first, second = records
        question_ref = dict(id=question["id"], version=question["version"])
        with r.transaction() as db:
            r.project(db, OWNER, "Prueba local de El futuro restringido", ident=PROJECT)
            db.execute("INSERT INTO members(project, actor, role) VALUES (?, ?, 'reviewer')", (PROJECT, REVIEWER))
            r.put(db, "objects", PROJECT, OWNER, dict(kind="question", text=question["text"], refs=[],
                                                    provenance="human", state="exploratory"), question["id"], 1)
            for record, source in zip((first, second), self.profiles.fixed["ordered_passages"], strict=True):
                pmcid = source["publication_version"].split(".")[0]
                verified = r.object(db, PROJECT, OWNER, dict(kind="source", text=pmcid,
                                   verification="Identidad y versión confirmadas en la prueba local."))
                source_ref = r.references(db, PROJECT, [verified])[0]
                r.put(db, "documents", PROJECT, OWNER, dict(
                    doi=source["doi"], origin="pubmed_central", identity="registered_pmcid", locator=pmcid,
                    publication_version=source["publication_version"], text=record["text"], level="full_text",
                    license="https://creativecommons.org/licenses/by/4.0/", source=source_ref),
                    source["document_id"], source["document_version"])
                documentary = dict(document=source["document_id"], version=source["document_version"],
                                   locator=record["locator"], consulted_by=OWNER, level="full_text")
                r.put(db, "objects", PROJECT, OWNER, dict(
                    kind="fragment", text=record["text"], refs=[source_ref, question_ref], provenance="human", state="original",
                    documentary=documentary), record["id"], record["version"])
            Adaptive(r).charter(db, PROJECT, OWNER, dict(
                purpose="Prueba local", questions=[question_ref], epistemology="Interpretativa", methodology="Humana",
                scope="Privado", ethics="Fuentes públicas", review="Manual", reason="Prueba", policy=dict(
                    level="AU1", real_budget=dict(currency="USD", project_micros=0, cycle_micros=0))))

    def respond(self, request, *, timeout):
        self.calls.append(request.data)
        self.received.set()
        if self.reply == "timeout":
            raise TimeoutError
        if self.reply == "hold" and not self.release.wait(3):
            raise TimeoutError
        wire = json.loads(request.data)
        refs = [{key: item[key] for key in ("id", "version")} for item in json.loads(wire["input"])["records"]]
        state = "insufficient_evidence" if self.reply == "abstain" else "advance"
        proposals = [] if state != "advance" else [dict(
            title="Propuesta local", transformation="Examinar el alcance.", kind="memo", types=["AV01"],
            argument="Justificación local.", refs=refs, counterevidence=[], limitations=[])]
        output = dict(operation="OP01", outcome=justification(state, refs), source_refs=refs,
                      proposed_objects=[], proposed_relationships=[], proposed_knowledge_events=proposals,
                      counterevidence=[], uncertainties=[], limitations=[], alternatives=[],
                      recommended_next_actions=[], requires_human_review=True)
        if self.reply == "bad_ref":
            output["outcome"]["refs"] = [dict(id="outside", version=1)]
        if self.reply == "bad_shape":
            output["extra"] = True
        model = MODEL if self.reply == "alias_model" else f"{MODEL}-{MODEL_VERSION}"
        return Response(encode(dict(id="local-response", model=model, service_tier="default", status="completed",
                                    usage=self.usage, output=[dict(type="message", role="assistant",
                                        content=[dict(type="output_text", text=json.dumps(output))])])))

    def authorize_slot(self, slot, grant=None):
        return self.api(f"{self.route}/{slot}/authorize", {"grant": grant or f"local-{slot}"})

    def run_slot(self, slot):
        return self.api(f"{self.route}/{slot}/run", {})

    def denied(self, route, payload, status, actor=OWNER):
        with self.assertRaises(HTTPError) as failure:
            self.api(route, payload, actor)
        self.assertEqual(failure.exception.code, status)

    def test_frozen_bodies_and_randomization(self):
        a, b = self.profiles.bodies["A"], self.profiles.bodies["B"]
        self.assertEqual(digest(a), "ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638")
        self.assertEqual(digest(b), "f16f82c42a98e4686f9fe0bc3507da9dd50e7b3394e9ba0005062c4c8a5edeef")
        base = json.loads(a)
        delta = ("Distingue protección social, transferencias, condiciones materiales, salud mental, "
                 "aspiraciones, expectativas, oportunidades efectivas y horizonte vital.")
        replacement = ("Identifica y distingue las dimensiones analíticamente pertinentes del problema investigado "
                       "a partir de los insumos disponibles.")
        self.assertEqual(base["instructions"].count(delta), 1)
        self.assertEqual(b, encode(dict(base, instructions=base["instructions"].replace(delta, replacement))))
        rng = self.profiles.manifest["randomization"]
        choices = rng["admissible_sequences"]
        idx = random.Random(int(rng["seed_hex"], 16)).randrange(len(choices))
        self.assertEqual(choices[idx], ["BA", "AB", "BA"])
        self.assertEqual("".join(slot["condition"] for slot in self.profiles.slots.values()), "BAABBA")

    def test_distinct_permits_exact_context_and_independent_bodies(self):
        self.denied(f"{self.route}/R01/authorize", {"grant": "local-R02"}, 403)
        self.denied(f"{self.route}/R02/authorize", {"grant": "local-R03"}, 403)
        self.denied(self.base + "/cognitive", dict(self.profiles.request_data(), grant="local-R02"), 403)
        legacy = replace(self.grants[1], id="calibration", experiment=None)
        self.execution.adapter.grants[legacy.id] = legacy
        self.denied(f"{self.route}/R02/authorize", {"grant": legacy.id}, 403)
        changed = replace(self.grants[0], id="changed", context_digest=self.grants[1].context_digest)
        self.execution.adapter.grants[changed.id] = changed
        self.denied(f"{self.route}/R01/authorize", {"grant": changed.id}, 403)
        self.denied(f"{self.route}/R01/authorize", {"grant": "local-R01", "instructions": "Otra"}, 400)
        self.authorize_slot("R02")
        self.denied(f"{self.route}/R02/run", {}, 409)
        self.assertEqual(self.calls, [])
        for slot, planned in self.profiles.slots.items():
            self.authorize_slot(slot)
            result = self.run_slot(slot)
            self.assertEqual(result["state"], "completed")
            self.assertEqual(result["attempts"], 1)
            self.assertEqual(result["cognitive_outcome"], "advance")
            self.assertEqual(result["metering"]["provider_usage"], self.usage)
            self.assertEqual(result["metering"]["cost_micros"], 5060)
            self.assertEqual(self.calls[-1], self.profiles.bodies[planned["condition"]])
            record = self.api(f"{self.route}/{slot}/result")
            self.assertEqual(record["execution_origin"], "transport_test")
            self.assertEqual(record["output_sha256"], digest(encode(record["output"])))
            self.assertTrue(record["output"]["proposed_knowledge_events"])
        self.assertEqual(self.run_slot("R01")["attempts"], 1)
        self.denied(f"{self.route}/R01/authorize", {"grant": "local-R01"}, 409)
        self.denied(f"{self.route}/R07/run", {}, 404)
        self.assertEqual(len(self.calls), 6)
        state = self.api(self.base)
        self.assertEqual((state["tasks"], state["runs"], state["events"], state["decisions"]), ([], [], [], []))
        self.denied(f"/api/projects/{self.execution.ledger}", None, 404)

    def test_concurrent_invocation_reserves_once_and_expired_lease_keeps_late_receipt(self):
        self.reply = "hold"
        self.authorize_slot("R01")
        with ThreadPoolExecutor() as executor:
            submitted = executor.submit(self.run_slot, "R01")
            try:
                self.assertTrue(self.received.wait(2))
                self.assertEqual(self.run_slot("R01")["state"], "reserved")
                with self.research.transaction() as db:
                    row = self.research.get(db, "tasks", self.execution.ledger, "R01")
                    row["reservation"]["expires"] = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
                    self.research.put(db, "tasks", self.execution.ledger, OWNER, row, "R01", row["version"] + 1)
                interrupted = self.run_slot("R01")
                self.assertEqual(interrupted["state"], "interrupted")
            finally:
                self.release.set()
            late = submitted.result()
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(late["reservation"]["run_id"], interrupted["reservation"]["run_id"])
        self.assertEqual(late["late_metering"]["provider_usage"], self.usage)
        self.assertEqual(late["debit_micros"], 57200)
        self.assertEqual(late["state"], "interrupted")

    def test_uncertain_delivery_carries_ceiling_and_blocks_later_slots(self):
        self.authorize_slot("R01")
        self.authorize_slot("R02")
        self.reply = "timeout"
        result = self.run_slot("R01")
        self.assertEqual((result["state"], result["technical_state"]), ("interrupted", "uncertain_delivery"))
        self.assertEqual(result["debit_micros"], 57200)
        self.assertIsNone(result["cognitive_outcome"])
        self.assertEqual(self.run_slot("R01"), result)
        self.denied(f"{self.route}/R02/run", {}, 409)
        self.assertEqual(len(self.calls), 1)

    def test_abstention_and_aggregate_budget(self):
        self.execution.budget = replace(self.execution.budget, aggregate_micros=60_000)
        self.reply = "abstain"
        self.authorize_slot("R01")
        self.authorize_slot("R02")
        result = self.run_slot("R01")
        self.assertEqual((result["state"], result["cognitive_outcome"]), ("completed", "insufficient_evidence"))
        self.denied(f"{self.route}/R02/run", {}, 409)
        self.assertEqual(len(self.calls), 1)

    def test_invalid_output_keeps_metering_and_stays_out_of_review_packet(self):
        self.reply = "bad_ref"
        self.authorize_slot("R01")
        result = self.run_slot("R01")
        self.assertEqual((result["state"], result["technical_state"]), ("review_required", "invalid_output"))
        self.assertEqual(result["metering"]["provider_usage"], self.usage)
        self.assertFalse(self.api(f"{self.route}/R01/result")["validated"])
        self.denied(f"{self.route}/packet", {}, 409)

    def test_unverified_input_and_configuration_keep_no_go(self):
        self.execution.adapter.transport.checks.clear()
        self.denied(f"{self.route}/R01/authorize", {"grant": "local-R01"}, 403)
        self.execution.adapter = None
        self.assertFalse(self.api(self.route)["configuration_loaded"])
        self.denied(f"{self.route}/R01/authorize", {"grant": "local-R01"}, 403)
        self.denied(f"{self.route}/R01/run", {}, 403)
        self.assertEqual(self.calls, [])

    def test_live_config_rejects_fixture_evidence_and_never_submits_on_load(self):
        config = dict(budget=asdict(self.execution.budget), tariff=self.transport.tariff_record,
                      input_checks={key: asdict(value) for key, value in self.transport.checks.items()},
                      grants=[asdict(grant) for grant in self.grants])
        path = self.research.path.with_name("local-test-config.json")
        path.write_bytes(encode(config))
        with self.assertRaises(ValueError):
            load_execution_config(path)
        for value in config["input_checks"].values():
            value["method"] = "deployment_validation"
        path.write_bytes(encode(config))
        with patch("openai_transport.build_opener") as opener:
            configured, approved = load_execution_config(path)
        opener.return_value.open.assert_not_called()
        self.assertEqual(configured.execution_origin, "external_provider")
        self.assertEqual(approved.aggregate_micros, 600_000)
        self.assertNotEqual(ExperimentalExecution(self.research, configured, approved).ledger, self.execution.ledger)
        self.assertEqual(self.calls, [])

    def test_unconfirmed_response_model_version_cannot_complete(self):
        self.reply = "alias_model"
        self.authorize_slot("R01")
        row = self.run_slot("R01")
        self.assertEqual((row["state"], row["technical_state"]), ("review_required", "model_version_unverified"))
        self.assertEqual(row["metering"]["provider_usage"], self.usage)
        self.assertFalse(self.api(f"{self.route}/R01/result")["validated"])

    def test_blinded_packet_and_versioned_human_assessment(self):
        for slot in self.profiles.slots:
            self.authorize_slot(slot)
            self.run_slot(slot)
        self.denied(f"{self.route}/packet", {}, 403, REVIEWER)
        packet = self.api(f"{self.route}/packet", {})
        self.assertEqual(self.api(f"{self.route}/packet", actor=REVIEWER), packet)
        self.assertEqual(self.api(f"{self.route}/packet", {}), packet)
        self.denied(self.route, None, 403, REVIEWER)
        self.denied(f"{self.route}/R01/result", None, 403, REVIEWER)
        self.denied(f"{self.route}/conditions", None, 403, REVIEWER)
        self.denied(f"{self.route}/reveal", {"reason": "Prematuro"}, 409)
        self.assertEqual(packet["execution_origin"], "transport_test")
        self.assertEqual({"alias", "output"}, set(packet["results"][0]))
        self.assertEqual(packet["common"], self.profiles.common_material())
        self.assertEqual(len({row["alias"] for row in packet["results"]}), 6)
        envelope = dict(packet, results=[{"alias": row["alias"]} for row in packet["results"]])
        self.assertNotIn("sha256", json.dumps(envelope))
        self.assertNotIn("instructions", json.dumps(envelope))
        statement = packet["results"][0]["output"]["outcome"]["justification"]
        unit = dict(field="/outcome/justification", start=0, end=len(statement), text=statement)
        criteria = {name: dict(value=2, units=[unit], justification="Juicio local.") for name in CRITERIA}
        assessment = dict(criteria=criteria, condition_guess="undetermined", guess_confidence="baja",
                          guess_justification="El contenido es compatible con ambas instrucciones.")
        alias = packet["results"][0]["alias"]
        review_route = f"{self.route}/evaluations/{alias}"
        self.denied(review_route, assessment, 403)
        self.denied(review_route, dict(assessment, global_quality=2), 400, REVIEWER)
        for row in packet["results"]:
            self.api(f"{self.route}/evaluations/{row['alias']}", assessment, actor=REVIEWER)
        self.denied(review_route, assessment, 409, REVIEWER)
        revealed = self.api(f"{self.route}/reveal", {"reason": "Rúbrica completa."})
        self.assertNotEqual([revealed["mapping"][row["alias"]]["repetition"] for row in packet["results"]],
                            list(self.profiles.slots))
        self.assertIn(self.api(f"{self.route}/conditions", actor=REVIEWER)["conditions"][alias], ("A", "B"))
        revised = self.api(review_route, dict(criteria=criteria, previous_version=1, reason="Rectificación",
                                             instructive_provenance="Exposición compartida."), actor=REVIEWER)
        self.assertEqual(revised["version"], 2)
        history = self.api(f"{self.route}/evaluations", actor=REVIEWER)
        versions = [row for row in history if row["alias"] == alias]
        self.assertEqual([row["stage"] for row in versions], ["blinded", "rectification"])
        self.assertEqual(versions[0]["condition_guess"], "undetermined")
