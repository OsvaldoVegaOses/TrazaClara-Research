import json
import unittest
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError

from cognitive import OUTCOMES, ProviderResult
from documents import match_publication
from orchestrator import Simulation
from provider import Grant, GuardedProvider
from research import Problem
from test_flow import HTTPFixture


def justification(state, refs):
    return dict(state=state, refs=refs, justification="Alcance limitado por los insumos.",
                limitations=["Pasaje acotado."], consequences="Revisar el uso del resultado.")


class Outcomes(Simulation):
    def execute(self, request, context):
        result = super().execute(request, context)
        state = request["objective"]
        if state in OUTCOMES - {"advance"} or state in {"mismatch", "missing", "bad_type"}:
            result["proposed_knowledge_events"] = [] if state != "mismatch" else result["proposed_knowledge_events"]
            result["outcome"] = justification(state if state in OUTCOMES else "insufficient_evidence", result["source_refs"])
        if state == "missing":
            result["outcome"].pop("consequences")
        if state == "bad_type":
            result["outcome"]["refs"] = []
        return result


class AT003(HTTPFixture, unittest.TestCase):
    adapter = Outcomes()

    def denied(self, code, route, data):
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + route, data)
        self.assertEqual(error.exception.code, code)

    def test_five_outcomes_and_invalid_combinations(self):
        subject = self.obj("question", "¿Qué omite la categoría?")
        for state in sorted(OUTCOMES):
            task = self.api(self.base + "/cognitive", dict(subject=subject, objective=state))
            run = self.api(self.base + f"/tasks/{task['id']}/run", dict(propose=True))
            self.assertEqual(run["outcome"]["state"], state)
            self.assertEqual(bool(run["events"]), state == "advance")
        for invalid in ("mismatch", "missing", "bad_type"):
            task = self.api(self.base + "/cognitive", dict(subject=subject, objective=invalid))
            failure = self.api(self.base + f"/tasks/{task['id']}/run", dict(propose=True))
            self.assertEqual(failure["error"], "invalid_output")
        self.assertEqual(len(self.api(self.base)["events"]), 1)
        self.assertEqual(len([item for item in self.api(self.base + "/review") if item["kind"] == "run"]), 4)

    def charter(self, question, **policy):
        settings = dict(level="AU1", max_tasks=2, catalogs=["crossref"])
        settings.update(policy)
        return self.api(self.base + "/charter", dict(purpose="Ejercicio auditado", questions=[question],
            epistemology="Interpretativa", methodology="Lectura situada", scope="Material público", ethics="Sin datos personales",
            review="Supervisada", reason="Iniciar ciclo", policy=settings))

    def test_dependencies_staleness_pause_evaluation_and_budget(self):
        question = self.obj("question", "¿Qué distingue expectativas y posibilidades?")
        self.charter(question, max_project_tasks=2)
        cycle = self.api(self.base + "/cycles", dict(trigger=question))
        source = self.obj("source", "Publicación de prueba", verification="Publicación ficticia confirmada")
        document = self.api(self.base + "/documents/manual", dict(
            source=source, level="abstract", text="Dos categorías", locator="p. 1", rights="Fixture", text_origin="publication"))
        passage = self.api(self.base + "/documents/passage", dict(
            document=document["id"], version=1, excerpt="Dos categorías", locator="p. 1", subjects=[question], consulted=True))
        root = f"/cycles/{cycle['id']}"
        cycle = self.api(self.base + root + "/assess", dict(version=cycle["version"], passages=[passage],
                                                          purpose="insufficient_categories"))
        plan_data = dict(version=cycle["version"], dependencies=dict(OP05=["OP01"]), reason="Delimitar antes de categorizar")
        self.denied(400, root + "/plan", dict(plan_data, dependencies=dict(OP05=["OP01"], OP01=["OP05"])))
        cycle = self.api(self.base + root + "/plan", plan_data)
        self.denied(409, root + "/prepare", dict(version=cycle["version"], operation="OP05", mode="simulation", reason="Ensayo"))
        self.api(self.base + "/epistemic", dict(subject=question, alternatives=["Otro marco"]))
        self.denied(409, root + "/prepare", dict(version=cycle["version"], operation="OP01", mode="simulation", reason="Ensayo"))
        cycle = self.api(self.base + root + "/plan", dict(plan_data, version=cycle["version"]))
        cycle = self.api(self.base + root + "/prepare", dict(version=cycle["version"], operation="OP01", mode="simulation",
                                                            reason="Usemos primero la alternativa autorizada."))
        task_route = f"/tasks/{cycle['task']}/run"
        cycle = self.api(self.base + root + "/decide", dict(version=cycle["version"], action="pause", reason="Esperar revisión."))
        self.denied(409, task_route, dict(propose=True))
        self.api(self.base + root + "/decide", dict(version=cycle["version"], action="resume", reason="Reanudar revisado."))
        result = self.api(self.base + task_route, dict(propose=True))
        self.assertEqual(result["events"], [])
        cycle = self.api(self.base)["cycles"][-1]
        self.denied(409, root + "/decide", dict(version=cycle["version"], action="reopen", reason="Continuar."))
        cycle = self.api(self.base + root + "/evaluate", dict(
            version=cycle["version"], decision="accept_result", adequacy="limited", reasons="Resultado válido."))
        cycle = self.api(self.base + root + "/decide", dict(version=cycle["version"], action="reopen", reason="Preparar OP05."))
        self.api(self.base + root + "/prepare", dict(
            version=cycle["version"], operation="OP05", mode="simulation", reason="Dependencia revisada."))
        self.denied(409, "/cognitive", dict(subject=question, objective="Tercera operación."))

    def test_partial_grounding_preserves_excluded_directions_and_movement_choices(self):
        claim = self.obj("claim", "Afirmación a contrastar")
        pointers = []
        for kind, role in (("supports", "corroborative"), ("contradicts", "contradictory")):
            obs = self.obj("observation", kind, classification=dict(level="research_record", natures=["observational"]))
            link = self.api(self.base + "/links", dict(kind=kind, left=obs, right=claim,
                evidence=dict(functions=[role], basis=["empirical"], justification="Alcance comparable",
                              method="Comparación", scope="Un caso")))
            pointers.append(self.api(self.base + f"/links/{link['id']}/review",
                dict(action="accept", version=1, reason="Relación pertinente")))
        profile = self.api(self.base + "/epistemic", dict(subject=claim, relationships=pointers[:1]))
        support = profile["grounding"]
        self.assertEqual((support["status"], support["coverage"]), ("favorable", "partial"))
        self.assertEqual(support["excluded"][0]["polarity"], "contrary")
        plan = self.api(self.base + "/complexity/recommend", dict(subject=claim, purpose="Preservar desacuerdos"))
        self.assertEqual(plan["selected"]["initial_operation"], "OP17")
        self.assertIn("OP13", plan["selected"]["operations"])

    def test_publication_without_doi_needs_matching_metadata(self):
        source = dict(text="Ficha", bibliography=dict(title="Trabajo, expectativas", authors=["Ana Ruiz"], year=2021))
        self.assertEqual(match_publication(source, dict(title="Trabajo expectativas", authors=["Ruiz"], years=[2021]),
                                           "PMC1"), "title_author")
        with self.assertRaises(Problem):
            match_publication(source, dict(title="Otra publicación", authors=["Ruiz"], years=[2021]), "PMC1")
        with self.assertRaises(Problem):
            match_publication(source, dict(title="Trabajo expectativas", authors=["Pérez"], years=[2021]), "PMC1")


class FixtureTransport:
    def __init__(self):
        self.calls = []
        self.interrupt = False

    def count_input(self, data):
        return 60

    def quote_micros(self, maximum_input, maximum_output, currency):
        return 50

    def submit(self, data, limits, *, idempotency_key, timeout):
        self.calls.append((json.loads(data), limits, idempotency_key, timeout))
        if self.interrupt:
            raise TimeoutError
        refs = self.calls[-1][0]["records"]
        output = dict(operation="OP01", outcome=justification("insufficient_evidence", refs),
                      source_refs=refs, proposed_objects=[], proposed_relationships=[], proposed_knowledge_events=[],
                      counterevidence=[], uncertainties=[], limitations=[], recommended_next_actions=[],
                      requires_human_review=True)
        return ProviderResult(output, usage=dict(input_tokens=60, output_tokens=10, total_tokens=70), cost=0.000037)


class ProviderAuthorization(HTTPFixture, unittest.TestCase):
    def setUp(self):
        self.transport = FixtureTransport()
        self.adapter = GuardedProvider("fixture", "fixture-model", self.transport, [])
        super().setUp()

    def test_exact_payload_single_use_receipts_and_interruption(self):
        subject = self.obj("question", "Contenido aprobado")
        self.api(self.base + "/charter", dict(purpose="Prueba", questions=[subject], epistemology="Interpretativa",
                 methodology="Prueba", scope="Información pública", ethics="Sin datos sensibles", review="Humana",
                 reason="Autorizar topes de prueba", policy=dict(level="AU1", real_budget=dict(
                     currency="USD", project_micros=100, cycle_micros=75))))
        payload = dict(subject=subject, objective="Examinar")
        preview = self.api(self.base + "/cognitive/preview", payload)
        self.assertEqual(self.transport.calls, [])
        expires = (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
        for ident in ("one", "two", "three"):
            self.adapter.grants[ident] = Grant(ident, self.project, "investigadora", "fixture", "fixture-model",
                                              "OP01", preview["digest"], "USD", 50, 100, 30, expires,
                                              charter_version=1)
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/cognitive", dict(payload, objective="No autorizado", grant="one"))
        self.assertEqual(error.exception.code, 403)
        task = self.api(self.base + "/cognitive", dict(payload, grant="one"))
        run = self.api(self.base + f"/tasks/{task['id']}/run", dict(propose=True))
        self.assertEqual((run["metering"]["cost_micros"], run["events"]), (37, []))
        self.assertEqual(self.transport.calls[0][0], preview["payload"])
        self.transport.interrupt = True
        other = self.api(self.base + "/cognitive", dict(payload, grant="two"))
        route = self.base + f"/tasks/{other['id']}/run"
        interrupted = self.api(route, dict(propose=True))
        self.assertEqual(interrupted["state"], "review_required")
        self.assertEqual(self.api(route, dict(propose=True)), interrupted)
        self.assertEqual(len(self.transport.calls), 2)
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/cognitive", dict(payload, grant="three"))
        self.assertEqual(error.exception.code, 409)
