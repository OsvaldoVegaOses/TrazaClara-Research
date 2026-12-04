import unittest
from urllib.error import HTTPError

from orchestrator import Simulation
from research import Problem
from test_flow import HTTPFixture


class ObservedAdapter(Simulation):
    model = "alternative-test-model"

    def __init__(self):
        self.requests = []
        self.extra_ref = None

    def execute(self, request, context):
        self.requests.append((request, context))
        output = super().execute(request, context)
        if self.extra_ref:
            output["proposed_knowledge_events"][0]["refs"].append(self.extra_ref)
        return output


class AT002(HTTPFixture, unittest.TestCase):
    def setUp(self):
        self.adapter = ObservedAdapter()
        self.calls = []
        super().setUp()

    def catalog_fetch(self, provider, query):
        self.calls.append((provider, query))
        if query == "límite":
            raise HTTPError(None, 429, "limited", {}, None)
        return [dict(external_id=provider + ":test", title="Ficha de prueba", doi="10.1234/test",
                     url="https://doi.org/10.1234/test", access_level="metadata")]

    def test_cognitive_vertical_restricts_context_and_preserves_review(self):
        reflection = self.obj("reflection", "¿Quién puede ensayar otro futuro?")
        question = self.obj("question", "¿Qué recursos hacen viable una trayectoria?")
        source = self.obj("source", "Registro fuera del contexto autorizado")
        for agent, operation, version in (("analyst", "OP01", 1), ("methodologist", "OP01", 1),
                                           ("analyst", "OP05", 1)):
            task = self.api(self.base + "/cognitive", dict(subject=reflection, inputs=[question], agent=agent,
                            objective="Delimitar las alternativas", operation=operation))
            result = self.api(self.base + f"/tasks/{task['id']}/run", dict(propose=True))
            self.assertEqual((result["mode"], result["model"], result["operation"], result["operation_version"]),
                             ("simulation", "alternative-test-model", operation, version))
            request, context = self.adapter.requests[-1]
            self.assertEqual(request["tools"], [])
            self.assertEqual({item["ref"]["id"] for item in context}, {reflection["id"], question["id"]})
            event = next(row for row in self.api(self.base)["events"] if row["id"] in result["events"])
            self.assertEqual((event["state"], event["origin"]), ("proposed", "simulation"))
            with self.research.transaction() as db, self.assertRaises(Problem) as error:
                self.research.review(db, self.project, "agent:analyst", event["id"], {}, human=True)
            self.assertEqual(error.exception.status, 403)
        self.adapter.extra_ref = source
        task = self.api(self.base + "/cognitive", dict(subject=reflection, objective="Salida inválida"))
        result = self.api(self.base + f"/tasks/{task['id']}/run", dict(propose=True))
        self.assertEqual(result["error"], "invalid_output")
        self.assertEqual(len(self.api(self.base)["events"]), 3)
        self.assertEqual(self.api(self.base + "/cognitive", dict(
            subject=source, objective="Examinar"))["state"], "abstained")

    def test_profile_permissions_and_bibliographic_cycle(self):
        question = self.obj("question", "¿Qué caracteriza esta afirmación?")
        unrelated = self.obj("source", "Documento de otra pregunta", verification="Lectura de prueba.")
        self.obj("fragment", "Pasaje de otra pregunta", refs=[unrelated])
        claim = self.obj("claim", "Propuesta de trabajo")
        profile = self.api(self.base + "/epistemic", dict(subject=claim,
            observation_frame=dict(observer="Equipo", position="Archivo", selection="Documentos públicos"),
            uncertainties=[dict(kind="causal", description="Mecanismo sin contrastar")],
            grounds=[dict(stance="coexisting", refs=[question], argument="Dos lecturas abiertas")],
            alternatives=["Otra escala temporal"], review_conditions=["Buscar nuevas fuentes"]))
        self.assertEqual(profile["subject"]["version"], claim["version"])
        self.assertEqual(self.api(self.base + "/cycles", dict(trigger=question))["state"], "abstained")
        self.api(self.base + "/charter", dict(
            purpose="Examinar alternativas", questions=[question], epistemology="Interpretativa",
            methodology="Archivo comparado", scope="Material público", ethics="Sin datos personales",
            review="Revisión humana", reason="Iniciar", policy=dict(level="AU1", catalogs=["crossref", "openalex"])))
        cycle = self.api(self.base + "/cycles", dict(trigger=question))
        self.assertEqual(cycle["selected"]["kind"], "bibliography")
        self.assertEqual(cycle["frontier"][0]["object"]["id"], question["id"])
        self.assertEqual(self.api(self.base + "/cycles", dict(trigger=question))["id"], cycle["id"])
        url = self.base + "/bibliography/search"
        with self.assertRaises(HTTPError) as error:
            self.api(url, dict(provider="crossref", query="pública"))
        self.assertEqual(error.exception.code, 400)
        self.assertEqual(self.calls, [])
        search = self.api(url, dict(provider="crossref", query="pública", public_query=True, cycle=cycle["id"]))
        self.assertEqual((search["state"], search["mode"]), ("completed", "simulation"))
        self.assertEqual(self.api(self.base)["cycles"][-1]["state"], "awaiting_sources")
        self.assertEqual(self.api(self.base)["links"], [])
        register = self.base + "/bibliography/register"
        first = self.api(register, dict(search=search["id"], index=0))
        self.assertEqual((first["provenance"], first["bibliography"]["access_level"]),
                         ("external_pending", "metadata"))
        self.assertTrue(first["simulation_in_foundation"])
        other = self.api(url, dict(provider="openalex", query="pública", public_query=True))
        self.assertEqual(self.api(register, dict(search=other["id"], index=0))["id"], first["id"])
        state = self.api(self.base)
        cycle_version = state["cycles"][-1]["version"]
        registered = [row for row in state["bibliography"] if row["id"] == search["id"]][-1]
        self.assertEqual(registered["registrations"][0]["source"]["id"], first["id"])
        assessed = self.api(self.base + f"/cycles/{cycle['id']}/assess", dict(version=cycle_version, passages=[]))
        self.assertEqual(assessed["state"], "abstained")
        self.assertEqual(self.api(self.base)["events"], [])
        self.assertEqual(self.api(url, dict(provider="crossref", query="límite", public_query=True))["error"], "http_429")
        self.api(self.base + "/members", dict(actor="externo", role="researcher", reason="Colaboración"))
        event = self.event()
        decision = dict(version=event["version"], action="accept", reason="Revisión")
        review = self.base + f"/events/{event['id']}/review"
        with self.assertRaises(HTTPError) as error:
            self.api(review, decision, actor="externo")
        self.assertEqual(error.exception.code, 403)
        self.api(self.base + "/members", dict(actor="externo", role="reviewer", reason="Revisión"))
        self.assertEqual(self.api(review, decision, actor="externo")["state"], "incorporated")
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/cycles", dict(trigger=question), actor="externo")
        self.assertEqual(error.exception.code, 403)
