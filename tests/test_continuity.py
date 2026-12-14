import unittest
from io import BytesIO
from urllib.error import HTTPError
from unittest.mock import patch

from documents import fetch_open_work
from orchestrator import Simulation
from test_flow import HTTPFixture


class CE004(HTTPFixture, unittest.TestCase):
    def link(self, claim, kind, scope, *, accept=True):
        observation = self.obj("observation", "Registro situado " + scope + " " + kind, classification=dict(
            level="research_record", natures=["documentary"]))
        relation = self.api(self.base + "/links", dict(kind=kind, left=observation, right=claim, evidence=dict(
            functions=["corroborative" if kind == "supports" else "contradictory"],
            basis=["empirical"], justification="Comparación dentro del alcance declarado.",
            method="Lectura comparada", scope=scope)))
        if accept:
            relation = self.api(self.base + f"/links/{relation['id']}/review", dict(
                action="accept", version=1, reason="Revisión de pertinencia y alcance."))
        return observation, relation

    def test_comparable_relations_and_review_alert_preserve_authorization(self):
        event = self.review(self.event(kind="claim"), "accept")
        claim = event["after"]
        positive_input, positive = self.link(claim, "supports", "Muestra A")
        _, contrary = self.link(claim, "contradicts", "Muestra A")
        _, noncomparable = self.link(claim, "contradicts", "Muestra B")
        _, pending = self.link(claim, "contradicts", "Muestra C", accept=False)
        _, unrelated = self.link(self.obj("claim", "Otro objeto"), "supports", "Muestra A")
        profile_url = self.base + "/epistemic"
        profile = dict(subject=claim, observation_frame=dict(observer="Equipo", position="Archivo", selection="Muestra A"),
                       uncertainties=[dict(kind="causal", description="Posible confusión")],
                       review_conditions=["Revisar si se actualiza un registro fuente."])
        result = self.api(profile_url, dict(profile, relationships=[positive, contrary, pending]))
        self.assertEqual(result["grounding"]["stance"], "coexisting")
        self.assertEqual(result["grounding"]["pending"][0]["review"], "proposed")
        self.assertEqual(result["uncertainties"][0]["kind"], "causal")
        with self.assertRaises(HTTPError) as error:
            self.api(profile_url, dict(profile, version=1, relationships=[unrelated]))
        self.assertEqual(error.exception.code, 409)
        result = self.api(profile_url, dict(profile, version=1, relationships=[positive, noncomparable]))
        self.assertEqual(result["grounding"]["stance"], "undetermined")
        self.assertCountEqual([group["stance"] for group in result["grounding"]["groups"]], ["favorable", "contrary"])
        self.obj("observation", "Revisión del registro", id=positive_input["id"], version=1)
        state = self.api(self.base)
        alert = next(row for row in state["activity"] if row["kind"] == "epistemic.review_required")
        self.assertEqual((alert["profile_version"], alert["conditions"]), (2, profile["review_conditions"]))
        status = next(row for row in state["object_status"] if row["id"] == claim["id"])
        self.assertEqual((status["status"], status["contested"], status["incorporation_decision"]),
                         ("authorized", True, event["decision"]))
        self.assertEqual([row for row in state["events"] if row["id"] == event["id"]][-1], event)


class CE005(HTTPFixture, unittest.TestCase):
    def document_fetch(self, ident):
        self.retrieved.append(ident)
        return dict(text="Texto completo de una prueba.", url="https://example.invalid/article",
                    doi="10.1234/test", license="https://creativecommons.org/licenses/by/4.0/")

    def charter(self, question, **data):
        manifest = dict(purpose="Delimitar mecanismos", questions=[question], epistemology="Interpretativa",
                        methodology="Lectura de publicaciones", scope="Material público", ethics="Datos públicos",
                        review="Revisión humana", reason="Ejercicio de continuidad",
                        policy=dict(level="AU1", catalogs=["crossref"], max_tasks=2))
        return self.api(self.base + "/charter", dict(manifest, **data))

    def material(self, question):
        source = self.obj("source", "Publicación del ejercicio", verification="Edición ficticia confirmada")
        imported = self.api(self.base + "/documents/manual", dict(
            level="abstract", source=source, locator="Resumen editorial", rights="Texto depositado para la prueba",
            text="Aspiraciones y trayectorias son conceptos distintos.", text_origin="publication"))
        self.assertEqual(imported["state"], "captured")
        passage_url = self.base + "/documents/passage"
        payload = dict(document=imported["id"], version=1, locator="Resumen, frase 1",
                       excerpt="Aspiraciones y trayectorias son conceptos distintos.", subjects=[question])
        for update in (dict(consulted=False), dict(consulted=True, excerpt="Cita ausente")):
            with self.assertRaises(HTTPError) as error:
                self.api(passage_url, dict(payload, **update))
            self.assertEqual(error.exception.code, 400)
        return source, self.api(passage_url, dict(payload, consulted=True, paraphrase="Distinguir los conceptos."))

    def test_abstention_reopening_alternatives_and_review(self):
        question = self.obj("question", "¿Qué distingue expectativas y trayectorias?")
        self.charter(question)
        cycle = self.api(self.base + "/cycles", dict(trigger=question))
        url = self.base + f"/cycles/{cycle['id']}"
        cycle = self.api(url + "/assess", dict(version=cycle["version"], passages=[]))
        self.assertEqual(cycle["state"], "abstained")
        source, passage = self.material(question)
        with self.assertRaises(HTTPError) as error:
            self.api(url + "/assess", dict(version=cycle["version"], passages=[source], purpose="Delimitar conceptos."))
        self.assertEqual(error.exception.code, 400)
        cycle = self.api(url + "/assess", dict(version=cycle["version"], passages=[passage], purpose="Delimitar conceptos."))
        self.assertEqual(passage["documentary"]["level"], "abstract")
        memo = self.api(self.base + "/documents/interpretation", dict(passage=passage, text="Una distinción a examinar."))
        self.assertEqual((memo["classification"]["level"], memo["refs"][0]["id"]),
                         ("analytical_interpretation", passage["id"]))
        self.assertEqual([item["operation"] for item in cycle["analysis_candidates"]], ["OP01", "OP05"])
        self.assertEqual(cycle["state"], "awaiting_analysis")
        self.assertIn("abstained", [row["state"] for row in self.api(self.base)["cycles"]])
        payload = dict(operation="OP01", version=cycle["version"], reason="Primero precisar la pregunta.")
        with self.assertRaises(HTTPError) as error:
            self.api(url + "/prepare", dict(payload, mode="real"))
        self.assertEqual(error.exception.code, 403)
        self.api(self.base + "/members", dict(actor="externo", role="reviewer", reason="Separación de funciones"))
        with self.assertRaises(HTTPError) as error:
            self.api(url + "/prepare", dict(payload, mode="simulation"), actor="externo")
        self.assertEqual(error.exception.code, 403)
        prepared = self.api(url + "/prepare", dict(payload, mode="simulation"))
        result = self.api(self.base + f"/tasks/{prepared['task']}/run", {"propose": False})
        self.assertEqual((result["mode"], result["operation"], result["cycle"]), ("simulation", "OP01", cycle["id"]))
        self.assertEqual({ref["id"] for ref in result["context"]}, {question["id"], passage["id"]})
        state = self.api(self.base)
        proposal = next(event for event in state["events"] if event["id"] in result["events"])
        decision = dict(version=state["cycles"][-1]["version"], action="reopen", reason="Examinar la alternativa.")
        with self.assertRaises(HTTPError) as error:
            self.api(url + "/decide", decision, actor="externo")
        self.assertEqual(error.exception.code, 409)
        self.api(self.base + f"/events/{proposal['id']}/review", dict(
            action="reject", version=proposal["version"], reason="Salida simulada de la prueba."), actor="externo")
        close = dict(decision, action="stop", reason="Cerrar la revisión.")
        for action in (close, decision):
            with self.assertRaises(HTTPError) as error:
                self.api(url + "/decide", action, actor="externo")
            self.assertEqual(error.exception.code, 409)
        self.assertEqual(self.api(self.base)["cycles"][-1], state["cycles"][-1])
        evaluated = self.api(url + "/evaluate", dict(version=close["version"], decision="reject_result",
                             adequacy="limited", reasons="Evaluación independiente de la propuesta."), actor="externo")
        closed = self.api(url + "/decide", dict(close, version=evaluated["version"]), actor="externo")
        self.assertEqual(closed["state"], "stopped")
        self.assertEqual(closed["history"], evaluated["history"])
        reopened = self.api(url + "/decide", dict(decision, version=closed["version"]), actor="externo")
        self.assertEqual(reopened["history"][0]["outcome"]["events"], result["events"])
        with self.assertRaises(HTTPError) as error:
            self.api(url + "/prepare", dict(payload, version=reopened["version"], mode="simulation"))
        self.assertEqual(error.exception.code, 409)
        prepared = self.api(url + "/prepare", dict(payload, version=reopened["version"], mode="simulation", operation="OP05"))
        stopped = self.api(url + "/decide", dict(version=prepared["version"], action="stop",
                                                reason="Se alcanzó el límite de preparación."), actor="externo")
        task = self.api(self.base + f"/tasks/{prepared['task']}/run", {"propose": True})
        self.assertEqual((stopped["state"], task["state"]), ("stopped", "cancelled"))
        self.assertEqual(len(stopped["history"]), 2)
        with self.assertRaises(HTTPError) as error:
            self.api(url + "/decide", dict(decision, version=stopped["version"]), actor="externo")
        self.assertEqual(error.exception.code, 409)

    def test_retrieval_requires_public_identifier_and_test_content_is_marked(self):
        self.retrieved = []
        source = self.obj("source", "Publicación registrada")
        url = self.base + "/documents/retrieve"
        for data in (dict(identifier="PMC1234"), dict(identifier="https://example.invalid", public_identifier=True)):
            with self.assertRaises(HTTPError) as error:
                self.api(url, dict(data, source=source))
            self.assertEqual(error.exception.code, 400)
        self.assertEqual(self.retrieved, [])
        document = self.api(url, dict(identifier="PMC1234", public_identifier=True, source=source))
        self.assertEqual((document["origin"], document["state"]), ("simulation", "captured"))
        self.assertEqual(self.retrieved, ["PMC1234"])
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/documents/passage", dict(
                document=document["id"], version=1, consulted=True, excerpt=document["text"], locator="p. 1"))
        self.assertEqual(error.exception.code, 400)
        self.assertEqual(self.api(self.base)["links"], [])


class RealAdapterBoundary(HTTPFixture, unittest.TestCase):
    class DisabledReal(Simulation):
        mode = "real"
        def execute(self, request, context):
            raise AssertionError("TCE real no debe invocarse")

    adapter = DisabledReal()

    def test_tce_real_requires_authorization_before_queue(self):
        subject = self.obj("question", "Pregunta reservada")
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/cognitive", dict(subject=subject, objective="Delimitar"))
        self.assertEqual(error.exception.code, 403)
        self.assertEqual(self.api(self.base)["runs"], [])


class OpenPublication(unittest.TestCase):
    def test_namespaced_record_requires_open_license_and_matched_identity(self):
        record = """<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">
          <GetRecord><record><metadata><article xmlns="https://jats.nlm.nih.gov/ns/archiving/1.4/">
          <front><article-meta><article-id pub-id-type="pmcid">PMC1234</article-id>
          <article-id pub-id-type="pmcid-ver">PMC1234.1</article-id>
          <title-group><article-title>Publicación de prueba</article-title></title-group>
          <permissions><license><license_ref>https://creativecommons.org/licenses/by/4.0/</license_ref>
          </license></permissions></article-meta></front><body><p>El cuerpo registrado.</p></body>
          </article></metadata></record></GetRecord></OAI-PMH>"""
        with patch("documents.build_opener") as opener:
            receiver = opener.return_value
            receiver.open.return_value = BytesIO(record.encode())
            work = fetch_open_work("PMC1234")
            self.assertEqual((work["publication_version"], work["text"]), ("PMC1234.1", "El cuerpo registrado."))
            for payload in (record.replace("licenses/by/4.0/", "closed"), record.replace(">PMC1234<", ">PMC1235<")):
                receiver.open.return_value = BytesIO(payload.encode())
                with self.assertRaises(ValueError):
                    fetch_open_work("PMC1234")
