import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from urllib.error import HTTPError

import test_flow
from research import Research


class EvidenceFlow(test_flow.HTTPFixture, unittest.TestCase):
    def test_unclassified_and_indirect_simulations_cannot_back_empirical_links(self):
        claim = self.obj("claim", "Afirmación de prueba.")
        source = self.obj("source", "Referencia bibliográfica sin clasificar.")
        reflection = self.obj("reflection", "¿Qué conviene comparar?")
        task = reflection["id"] + "-1"
        run = self.api(f"{self.base}/tasks/{task}/run", {"propose": True})
        event = self.api(self.base)["events"][-1]
        self.assertEqual(run["events"], [event["id"]])
        origin = self.review(event, "accept")["after"]
        reading = self.obj("memo", "Derivación intermedia.", refs=[origin])
        evidence = dict(functions=["corroborative"], basis=["empirical"], method="Lectura",
                        scope="Caso", justification="Intento de respaldo.")
        observed = dict(level="research_record", natures=["observational"])
        derivative = self.obj("observation", "Derivación adicional.", refs=[reading], classification=observed)
        self.assertTrue(derivative["simulation_in_foundation"])
        for item in (source, derivative):
            with self.assertRaises(HTTPError) as error:
                self.api(self.base + "/links", dict(kind="supports", left=item, right=claim, evidence=evidence))
            self.assertEqual(error.exception.code, 400)
        uncertain = self.api(self.base + "/links", dict(kind="supports", left=source, right=claim,
                             evidence=dict(evidence, basis=["undetermined"])))
        self.assertEqual(uncertain["evidence"]["basis"], ["undetermined"])

    def test_vigency_and_controversy_keep_the_history(self):
        incorporated = self.review(self.event(kind="claim"), "accept")
        claim = incorporated["after"]
        origin = self.obj("observation", "Observación en sentido contrario.")
        evidence = dict(functions=["contradictory"], basis=["undetermined"], method="Contraste",
                        scope="Caso", justification="La interpretación tiene una alternativa.")
        self.api(self.base + "/links", dict(kind="contradicts", left=origin, right=claim, evidence=evidence))

        def status():
            return next(row for row in self.api(self.base)["object_status"] if row["id"] == claim["id"])

        self.assertEqual(status()["status"], "authorized")
        self.assertTrue(status()["contested"])
        superseded = self.review(incorporated, "supersede")
        self.assertEqual(status()["status"], "superseded")
        self.assertEqual(status()["decision"], superseded["decision"])
        self.assertEqual(status()["incorporation_decision"], incorporated["decision"])
        self.assertIn(claim, self.api(self.base)["objects"])

    def test_evidence_identity_and_relation_history(self):
        actor_record = self.obj("reflection", "Testimonio sintético de prueba.",
                                classification=dict(level="actor_interpretation",
                                                    natures=["testimonial", "discursive"]))
        reading = self.obj("memo", "Lectura del equipo, independiente del testimonio.",
                           refs=[actor_record], classification=dict(level="analytical_interpretation"))
        self.assertEqual(actor_record["provenance"], "internal")
        self.assertIsNone(actor_record["verification"])
        self.assertNotEqual(actor_record["classification"]["level"], reading["classification"]["level"])
        claim = self.obj("claim", "Una afirmación exploratoria.")
        alternative = self.obj("claim", "Una afirmación alternativa.")
        evidence = dict(functions=["interpretive"], basis=["empirical"], method="Lectura situada",
                        scope="Testimonio individual", justification="Expresión de una interpretación situada.",
                        limitations=["Sin alcance poblacional."])
        one = self.api(self.base + "/links", dict(kind="supports", left=actor_record, right=claim, evidence=evidence))
        two = self.api(self.base + "/links", dict(
            kind="questions", left=actor_record, right=alternative,
            evidence=dict(evidence, functions=["problematizing", "contradictory"])))
        review = self.api(self.base + "/links/" + one["id"] + "/review",
                          dict(action="accept", version=1, reason="Se limita a la lectura situada."))
        self.assertEqual(two["left"], one["left"])
        self.assertNotEqual(two["right"], one["right"])
        self.assertEqual(review["version"], 2)
        self.assertEqual(review["evidence"], one["evidence"])
        self.assertIn(one, self.api(self.base)["links"])
        theory = self.obj("concept", "Argumento conceptual.",
                          classification=dict(level="theoretical_construction", natures=["theoretical_argumentative"]))
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/links", dict(kind="supports", left=theory, right=claim, evidence=evidence))
        self.assertEqual(error.exception.code, 400)
        result = self.api(self.base + "/links", dict(
            kind="supports", left=theory, right=claim, evidence=dict(evidence, basis=["theoretical"])))
        self.assertEqual(result["evidence"]["basis"], ["theoretical"])

    def case(self):
        claim = self.obj("claim", "El contraste explora las condiciones del fenómeno.")
        origin = self.obj("source", "Documento de referencia local dentro de la prueba.")
        fragment = self.obj("fragment", "Extracto sintético de ese documento.", refs=[origin])
        digest = self.obj("source", "Reelaboración sintética de la misma fuente.",
                          classification=dict(provenance=dict(basis="secondary", dependencies=[origin])))
        return dict(subject=claim, modalities=["TR03", "TR04"], purpose="Comparar alcance",
                    justification="Los marcos explican dimensiones distintas.", criteria="Unidad, escala y método.",
                    frameworks=["Marco A", "Marco alternativo"], limitations=["Dependencia documental"],
                    inputs=[dict(ref=fragment, method="Análisis documental", scale="Barrio", unit="Fragmento"),
                            dict(ref=digest, method="Comparación temática", scale="País", unit="Documento")],
                    participation="agent_contrast", participants=[
                        dict(kind="agent", name=name, model="simulated-v1", context="mismo contexto")
                        for name in ("A", "B")])

    def transition(self, case, action, **data):
        return self.api(f"{self.base}/triangulations/{case['id']}/transition",
                        dict(action=action, version=case["version"], reason="Justificación humana", **data))

    def test_triangulation_divergence_dependency_and_derivation(self):
        data = self.case()
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/triangulations", dict(data, modalities=["TR02"], participation="human_researchers"))
        self.assertEqual(error.exception.code, 400)
        case = self.api(self.base + "/triangulations", data)
        self.assertEqual(case["participation"], "agent_contrast")
        self.assertEqual(len(case["source_groups"]), 1)
        self.assertEqual(case["source_groups"][0]["independence"], "shared_origin")
        self.assertEqual({i["unit"] for i in case["inputs"]}, {"Fragmento", "Documento"})
        self.assertEqual({i["scale"] for i in case["inputs"]}, {"Barrio", "País"})
        self.assertEqual(len({i["method"] for i in case["inputs"]}), 2)
        approved = self.transition(case, "approve")
        route = f"{self.base}/triangulations/{case['id']}/assist"
        assistance = self.api(route, dict(version=approved["version"]))
        self.assertEqual(assistance, self.api(route, dict(version=approved["version"])))
        self.assertEqual(assistance["mode"], "simulation")
        self.assertEqual(set(assistance["roles"]), {"methodologist", "integrator", "contradictor", "auditor"})
        completed = self.transition(approved, "complete", results=[
            dict(type="divergence", description="Los marcos discrepan en el alcance."),
            dict(type="conceptual_emergence", description="Distinguir alcance vivido y alcance institucional.")])
        self.assertEqual(completed["state"], "pending_review")
        self.assertEqual(len(completed["results"]), 2)
        self.assertEqual(self.api(self.base)["events"], [])
        reused = self.api(self.base + "/operations", dict(
            operation="OP16", objective="Reutilizar contraste", technique="Contraste documentado",
            inputs=[data["subject"]], triangulation=completed))
        started = self.api(f"{self.base}/operations/{reused['id']}/transition",
                           dict(action="start", version=1, reason="Reusar los resultados."))
        recorded = self.api(f"{self.base}/operations/{reused['id']}/transition", dict(
            action="complete", version=started["version"], reason="Conservar procedencia.",
            output=dict(summary="Contraste", justification="Operación CE-002 documentada.")))
        self.assertEqual(recorded["output"]["details"]["case_results"], completed["results"])
        event = self.api(f"{self.base}/triangulations/{case['id']}/derive",
                         dict(version=completed["version"], result=1, proposal=dict(
                             title="Categoría conceptual", types=["AV02"], transformation="Alcance vivido",
                             argument="Distingue niveles comparados en el contraste.")))
        self.assertEqual(event["state"], "proposed")
        self.assertEqual(event["operation"], dict(case=case["id"], version=completed["version"], result=1))
        state = self.api(self.base)
        self.assertEqual(state["triangulations"][0], case)
        self.assertEqual(state["triangulations"][-1]["operations"][0]["event"], event["id"])
        self.assertIn("interpretation.divergence_detected", {row["kind"] for row in state["activity"]})
        self.assertEqual(self.review(event, "accept")["after"]["kind"], "concept")

    def test_abstention_and_configurable_validity(self):
        case_data = self.case()
        case = self.api(self.base + "/triangulations", case_data)
        self.assertEqual(self.transition(case, "abstain")["state"], "not_pertinent")
        profile = self.api(self.base + "/profiles", dict(
            epistemologies=["Interpretativa"], methodologies=["Análisis documental"],
            dimensions=["interpretive", "causal"]))
        assessment = self.api(self.base + "/assessments", dict(claim=case_data["subject"]))
        self.assertEqual(assessment["profile_version"], profile["version"])
        result = self.api(f"{self.base}/assessments/{assessment['id']}/record", dict(
            version=1, integrity="Se conserva el documento.", fidelity="Lectura acotada.",
            empirical_grounding="Insuficiente para generalizar.",
            dimensions=dict(interpretive=dict(status="assessed", justification="Se distinguieron lecturas."),
                            causal=dict(status="not_applicable", justification="El propósito es interpretativo."))))
        self.assertEqual(result["dimensions"]["causal"]["status"], "not_applicable")
        self.assertEqual(self.api(self.base)["events"], [])


class Migration(unittest.TestCase):
    def test_v1_records_survive_upgrade(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "v1.sqlite3"
            with closing(sqlite3.connect(path)) as db, db:
                for table in ("projects", "objects", "events", "decisions", "activity", "tasks", "runs", "links"):
                    db.execute(f"""CREATE TABLE {table}(
                        seq INTEGER PRIMARY KEY, project TEXT NOT NULL, id TEXT NOT NULL,
                        version INTEGER NOT NULL, body TEXT NOT NULL, UNIQUE(project,id,version))""")
                db.execute("CREATE TABLE members(project TEXT, actor TEXT, PRIMARY KEY(project,actor))")
                db.execute("PRAGMA user_version=1")
                db.execute("INSERT INTO projects(project,id,version,body) VALUES('p','p',1,?)",
                           ('{"id":"p","title":"Proyecto anterior"}',))
                db.execute("INSERT INTO members VALUES('p','owner')")
            research = Research(path)
            with research.transaction() as db:
                research.access(db, "p", "owner")
                self.assertEqual(research.get(db, "projects", "p", "p")["title"], "Proyecto anterior")
                self.assertEqual(research.rows(db, "triangulations", "p"), [])
                self.assertEqual(research.rows(db, "memory_reviews", "p"), [])
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 8)
