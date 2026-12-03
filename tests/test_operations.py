import unittest
from urllib.error import HTTPError

from test_flow import HTTPFixture


class OperationFlow(HTTPFixture, unittest.TestCase):
    def operation(self, code, inputs, **data):
        return self.api(self.base + "/operations", dict(
            operation=code, inputs=inputs, objective="Ejercicio de prueba", technique="Lectura conceptual", **data))

    def transition(self, op, action, **data):
        return self.api(f"{self.base}/operations/{op['id']}/transition",
                        dict(action=action, version=op["version"], reason="Motivo de prueba", **data))

    def complete(self, op, details, **data):
        return self.transition(self.transition(op, "start"), "complete", output=dict(
            summary="Resultado propuesto", justification="Argumento auditable", details=details, **data))

    def test_vertical_chain_and_lineage(self):
        reflection = self.obj("reflection", "¿Qué implica pensar la reducción estatal como homogénea?")
        self.assertEqual(reflection["refs"], [])
        question = self.obj("question", "¿Se redujo el Estado?")
        problem = self.complete(self.operation("OP01", [reflection, question]), dict(
            original_question=question["text"], naturalized_categories=["Homogeneidad"],
            boundaries="Funciones sociales", omissions=["Variación temporal"],
            alternative_questions=["¿Qué funciones cambiaron?"],
            methodological_consequences=["Comparar funciones."]), assumptions=["Supuesto revisable"])
        concept = self.complete(self.operation("OP05", [reflection], parents=[problem["id"]]), dict(
            formation="analytical_category", definition="Futuros percibidos", genealogy=["Reflexión inicial"],
            dimensions=["Expectativas"], boundaries="Ejercicio", nearby_concepts=["Aspiración"],
            distinctions="Posibilidad y expectativa", theoretical_basis="Argumentación",
            empirical_basis="No disponible", examples=[], counterexamples=[], operationalization=["Pendiente"]))
        obj = self.obj("concept", "Horizonte vital preliminar", refs=[reflection])
        critique = self.complete(self.operation("OP17", [obj], parents=[concept["id"]]), dict(
            definitions="Distinguir expectativas", scope="Exploratorio", interpretive_adequacy="Por examinar",
            grounding="Argumento conceptual", counterexamples=[], alternatives=["Estabilidad económica"],
            source_dependencies=[], generalization_risk="Universo aún indefinido",
            normative_distinction="Separar valoraciones y descripciones"))
        reform = self.complete(self.operation("OP19", [obj], parents=[critique["id"]]), dict(
            previous=obj["text"], replacement="Conjunto de futuros accesibles percibidos",
            change_reason="Precisar el carácter de expectativa", target=obj))
        state = self.api(self.base)
        self.assertEqual(state["events"], [])
        self.assertFalse(any(o["kind"] == "claim" for o in state["objects"]))
        event = self.event(types=["AV02"], transformation=reform["output"]["details"]["replacement"],
                           operations=[concept, critique, reform], refs=[reflection], target=obj)
        self.assertEqual(event["state"], "proposed")
        incorporated = self.review(event, "accept")
        self.assertEqual(incorporated["before"], obj)
        self.assertEqual(incorporated["after"]["concept_formation"]["status"], "emerging")
        lineage = self.api(f"{self.base}/objects/{obj['id']}/lineage")
        self.assertEqual({op["definition"] for op in lineage["operations"]}, {"OP01", "OP05", "OP17", "OP19"})
        self.assertIn(question, lineage["objects"])
        self.assertIn(reflection, lineage["objects"])
        self.assertEqual(lineage["current"]["version"], 2)
        self.assertTrue(any(d["action"] == "accept" for d in lineage["decisions"]))

    def test_interpretation_rejection_and_abduction(self):
        source = self.obj("source", "Documento sintético en base de prueba.")
        fragment = self.obj("fragment", "Fragmento sintético.", refs=[source])
        interpretation = self.complete(self.operation("OP08", [fragment]), dict(
            context="Contexto de prueba", unit="Fragmento", scope="Caso",
            interpretation="Lectura situada por revisar"))
        rejected = self.transition(interpretation, "reject")
        self.assertEqual(rejected["inputs"][0]["id"], fragment["id"])
        with self.assertRaises(HTTPError) as error:
            self.event(operations=[interpretation])
        self.assertEqual(error.exception.code, 409)
        abductive = self.complete(self.operation("OP13", [fragment]), dict(
            expectation="Esperábamos estabilidad", anomaly="Variación no anticipada",
            surprise="Contradice la expectativa inicial", alternatives=["Cambio de función", "Cambio del contexto"],
            available_basis="Contraste conceptual", observables=["Variación entre funciones"],
            tests=["Contrastar períodos"]), observations=[
                dict(kind="fold", refs=[fragment], context="Unidad textual", relevance="Abre una dimensión inesperada.",
                     alternatives=["Variación de práctica", "Variación de lenguaje"], questions=["¿En qué varía?"])])
        self.assertEqual(len(abductive["output"]["details"]["alternatives"]), 2)
        self.assertEqual(abductive["output"]["observations"][0]["status"], "proposed")
        self.assertEqual(self.api(self.base)["events"], [])

        formal = self.complete(self.operation("OP08", [fragment], mode="formal"), dict(
            context="Documento acotado", unit="Fragmento", scope="Un caso", interpretation="Lectura delimitada"))
        event = self.event(kind="claim", mode="formal", refs=[fragment], operations=[formal])
        with self.assertRaises(HTTPError) as error:
            self.review(event, "accept")
        self.assertEqual(error.exception.code, 409)
        event = self.review(event, "review")
        with self.assertRaises(HTTPError) as error:
            self.review(event, "accept")
        self.assertEqual(error.exception.code, 409)
        self.transition(formal, "accept")
        incorporated = self.review(event, "accept")
        self.assertEqual(incorporated["after"]["mode"], "formal")
        self.assertEqual(incorporated["after"]["classification"]["level"], "analytical_interpretation")

    def test_agent_permissions_future_capabilities_and_abstention(self):
        question = self.obj("question", "¿Qué cambia al precisar la escala?")
        catalog = {row["id"]: row for row in self.api(self.base)["catalog"]}
        self.assertIn("analyst", catalog["OP05"]["agents"])
        self.assertIn("analyst", catalog["OP01"]["agents"])
        self.assertIn("methodologist", catalog["OP01"]["agents"])
        self.assertEqual(catalog["OP14"]["state"], "future")
        with self.assertRaises(HTTPError) as error:
            self.operation("OP14", [question])
        self.assertEqual(error.exception.code, 409)
        route = self.base + "/operations/simulate"
        for agent in ["analyst", "methodologist"]:
            completed = self.api(route, dict(operation="OP01", agent=agent, inputs=[question], objective="Ensayo"))
            self.assertEqual(completed["origin"], "simulation")
            self.assertEqual(completed["state"], "completed")
            self.assertTrue(completed["agent_run"])
        with self.assertRaises(HTTPError) as error:
            self.api(route, dict(operation="OP01", agent="librarian", inputs=[question], objective="Ensayo"))
        self.assertEqual(error.exception.code, 403)
        source = self.obj("source", "Una fuente registrada.")
        result = self.api(self.base + "/operations/recommend", dict(subject=source, purpose="Registrar procedencia."))
        self.assertEqual(result["state"], "abstained")
        self.assertEqual(self.api(self.base)["events"], [])
