from datetime import timedelta
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from experimental import FrozenProfiles
from orchestrator import ResearchOrchestrator
import planning
from provider import CALIBRATION_SCOPE, Grant, GuardedProvider, encode
from research import Problem, Research
import tce_calibration as calibration
import test_lrc001


class Response(io.BytesIO):
    status = 200
    headers = {"apim-request-id": "calibration-fixture"}


class Calibration(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.research = Research(Path(folder.name) / "case.sqlite3")
        self.profiles = FrozenProfiles()
        test_lrc001.LRC001.load_context(self)
        self.actor = test_lrc001.OWNER
        self.calls = []
        self.deployment = dict(calibration.DEPLOYMENT, etag="fixture")
        self.reply = "advance"
        self.input_tokens = 930
        now = calibration.utc_now()
        self.approval = dict(scope=CALIBRATION_SCOPE, approved_at=now.isoformat(),
                             approval_reference="Aprobación local sintética.", accepts_residual_risk=True,
                             plan_version=3)
        transport = calibration.CalibrationResponses(
            self.approval, {"commit": "fixture"}, read_deployment=lambda: self.deployment.copy(),
            open_request=self.respond)
        self.grant = Grant("cal-fixture", calibration.PROJECT, self.actor, calibration.PROVIDER,
                           calibration.MODEL, "OP01", calibration.BODY_SHA256, "USD", 100_000, 6000, 4000,
                           (now + timedelta(minutes=15)).isoformat(), 2)
        self.adapter = GuardedProvider(calibration.PROVIDER, calibration.MODEL, transport, [self.grant])
        self.orchestrator = ResearchOrchestrator(self.research, self.adapter)
        self.stage_fixture()
        environ = patch.dict(os.environ, {"OPENAI_API_KEY": "local-fixture-credential"})
        environ.start()
        self.addCleanup(environ.stop)

    def stage_fixture(self):
        r = self.research
        project = calibration.PROJECT
        with r.transaction() as db:
            charter = r.latest(db, "charters", project)[-1]
            charter["policy"]["real_budget"] = None
            db.execute("UPDATE charters SET body=? WHERE project=?", (json.dumps(charter), project))
            candidates = [self.profiles.request_data()]
            plan = planning.build(r, db, project, candidates, charter["policy"], {"version": 1})
            r.put(db, "cycles", project, self.actor, dict(
                state="awaiting_analysis", snapshot={"charter": 1}, plan=plan,
                analysis_candidates=candidates, history=[]), calibration.CYCLE, 6)

    def respond(self, request, *, timeout):
        self.calls.append((request.data, timeout))
        if self.reply == "timeout":
            raise TimeoutError
        if self.reply == "denied":
            rejected = io.BytesIO(encode(dict(error={"code": "invalid_parameter", "message": "Fixture"})))
            raise HTTPError(request.full_url, 400, "Fixture", Response.headers, rejected)
        if self.reply == "changed":
            self.deployment["etag"] = "changed"
        refs = [{k: record[k] for k in ("id", "version")}
                for record in json.loads(json.loads(request.data)["input"])["records"]]
        output = dict(operation="OP01", outcome=dict(state="advance", refs=refs,
                          justification="Justificación verificable.", limitations=[], consequences="Revisar."),
                      source_refs=refs, proposed_objects=[], proposed_relationships=[],
                      proposed_knowledge_events=[dict(title="Propuesta", transformation="Acotar.", kind="memo",
                          types=["AV01"], argument="Fundamento.", refs=refs, counterevidence=[], limitations=[])],
                      counterevidence=[], uncertainties=[], limitations=[], alternatives=[],
                      recommended_next_actions=[], requires_human_review=True)
        if self.reply == "invalid":
            output["foreign"] = "Campo fuera del esquema."
        text = json.dumps(output)
        return Response(encode(dict(id="resp_fixture", status="completed", service_tier="default",
            model=f"{calibration.MODEL}-{calibration.MODEL_VERSION}",
            usage=dict(input_tokens=self.input_tokens, output_tokens=100, total_tokens=self.input_tokens + 100,
                       input_tokens_details={"cached_tokens": 0}, output_tokens_details={"reasoning_tokens": 30}),
            output=[dict(type="reasoning", summary=["fixture privado"]),
                    dict(type="message", role="assistant", content=[dict(type="output_text", text=text)])])))

    def queue(self):
        return calibration.queue_observation(self.research, self.orchestrator, self.actor, self.grant.id)

    def run_one(self):
        cycle = self.queue()
        result = self.orchestrator.run(calibration.PROJECT, self.actor, cycle["task"], True)
        with self.research.transaction(write=False) as db:
            task = self.research.get(db, "tasks", calibration.PROJECT, cycle["task"])
            events = self.research.rows(db, "events", calibration.PROJECT)
        self.assertEqual(events, [])
        return task, result

    def test_approved_body_receipt_and_human_review_without_knowledge_event(self):
        task, run = self.run_one()
        evidence = task["calibration_evidence"]
        self.assertEqual(self.calls, [(self.profiles.bodies["A"], 180)])
        self.assertEqual(run["outcome"]["state"], "advance")
        self.assertEqual(run["events"], [])
        self.assertEqual(evidence["classification"], "valid_cognitive_output")
        self.assertEqual(evidence["execution_origin"], "transport_test")
        self.assertEqual(evidence["observation"]["version_evidence"], "direct")
        self.assertEqual(evidence["observation"]["http_status"], 200)
        self.assertEqual(evidence["observation"]["provider_usage"]["output_tokens_details"]["reasoning_tokens"], 30)
        self.assertNotIn("fixture privado", json.dumps(evidence))
        self.assertEqual(task["reservation"]["external"]["ceiling_micros"], 100_000)
        self.assertIsNone(task["reservation"]["external"]["input_tokens"])
        self.assertIsNone(evidence["metering"]["cost_micros"])
        self.assertEqual(evidence["metering"]["reference_cost_micros"], 3146)

    def test_requires_vigorous_explicit_approval_and_cycle(self):
        transport = self.adapter.transport
        transport.approval["accepts_residual_risk"] = False
        with self.assertRaises(Problem):
            self.queue()
        transport.approval["accepts_residual_risk"] = True
        transport.approval["approved_at"] = (calibration.utc_now() - timedelta(days=1)).isoformat()
        with self.assertRaises(Problem):
            self.queue()
        self.assertEqual(self.calls, [])
        with self.research.transaction(write=False) as db:
            self.assertEqual(self.research.get(db, "cycles", calibration.PROJECT, calibration.CYCLE)["version"], 6)

    def test_preflight_rejection_does_not_send(self):
        self.deployment["version"] = "other"
        task, _ = self.run_one()
        self.assertEqual(task["calibration_evidence"]["classification"], "request_rejected")
        self.assertIsNone(task["calibration_evidence"]["observation"]["sent_at"])
        self.assertEqual(self.calls, [])

    def test_uncertainty_keeps_reservation_without_retry(self):
        self.reply = "timeout"
        task, _ = self.run_one()
        result = self.orchestrator.run(calibration.PROJECT, self.actor, task["id"], False)
        self.assertEqual(task, result)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(task["calibration_evidence"]["classification"], "uncertain_delivery")
        self.assertEqual(task["reservation"]["external"]["ceiling_micros"], 100_000)
        self.assertIsNone(task["metering"]["cost_micros"])

    def test_invalid_response_and_usage_limit_leave_evidence(self):
        self.reply = "invalid"
        self.input_tokens = 6100
        task, _ = self.run_one()
        self.assertEqual(task["state"], "review_required")
        evidence = task["calibration_evidence"]
        self.assertEqual(evidence["classification"], "external_output_invalid")
        self.assertFalse(evidence["metering"]["input_output_limits_met"])
        self.assertIn("foreign", evidence["analytical_output"])
        self.assertEqual(evidence["observation"]["provider_usage"]["input_tokens"], 6100)

    def test_http_rejection_preserves_error_identifier(self):
        self.reply = "denied"
        task, _ = self.run_one()
        evidence = task["calibration_evidence"]
        self.assertEqual(evidence["classification"], "request_rejected")
        self.assertEqual(evidence["observation"]["http_status"], 400)
        self.assertEqual(evidence["observation"]["error_code"], "invalid_parameter")

    def test_postflight_change_quarantines_output_without_erasing_evidence(self):
        self.reply = "changed"
        task, _ = self.run_one()
        evidence = task["calibration_evidence"]
        self.assertEqual(evidence["classification"], "incompatible_response")
        self.assertFalse(evidence["observation"]["deployment_unchanged"])
        self.assertIsNotNone(evidence["analytical_output"])
