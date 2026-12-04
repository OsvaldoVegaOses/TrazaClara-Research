import unittest
from urllib.error import HTTPError

from complexity import ADVANCE_TYPES, MOVEMENTS
from epistemic import UNCERTAINTIES
from test_flow import HTTPFixture


class ComplexityAcceptance(HTTPFixture, unittest.TestCase):
    def reject(self, code, path, payload, actor="investigadora"):
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + path, payload, actor=actor)
        self.assertEqual(error.exception.code, code)

    def reviewed_evidence(self, subject, positive, territory):
        item = self.obj("observation", "Registro independiente", classification=dict(
            level="research_record", natures=["observational"]))
        link = self.api(self.base + "/links", dict(
            kind="supports" if positive else "contradicts", left=item, right=subject,
            evidence=dict(functions=["corroborative" if positive else "contradictory"], basis=["empirical"],
                          justification="Lectura situada", method="Comparación", scope="Programa local",
                          scope_dimensions=dict(territorial=territory))))
        return self.api(self.base + f"/links/{link['id']}/review", dict(
            version=1, action="accept", reason="Relación pertinente para su alcance."))

    def test_authorization_presence_opposition_and_scope_are_distinct(self):
        hypothesis = self.review(self.event(kind="hypothesis"), "accept")["after"]
        url = self.base + "/epistemic"
        profile = self.api(url, dict(subject=hypothesis, sufficiency=dict(status="insufficient", reason="Falta contraste")))
        self.assertEqual(profile["authorization"]["status"], "authorized")
        self.assertEqual(profile["sufficiency"]["status"], "insufficient")
        self.assertEqual(profile["grounding"]["status"], "none")
        self.reviewed_evidence(hypothesis, True, "A")
        self.reviewed_evidence(hypothesis, False, "B")
        profile = self.api(url, dict(subject=hypothesis, version=1))
        self.assertEqual(profile["grounding"]["comparison"], "scope_dependent")
        self.assertIsNone(profile["grounding"]["status"])
        self.assertCountEqual([g["stance"] for g in profile["grounding"]["groups"]], ["favorable", "contrary"])
        self.reviewed_evidence(hypothesis, False, "A")
        profile = self.api(url, dict(subject=hypothesis, version=2))
        group = next(g for g in profile["grounding"]["groups"] if g["scope_dimensions"]["territorial"] == "A")
        self.assertEqual(group["stance"], "coexisting")
        self.assertTrue(group["favorable"][0]["left"]["id"])
        self.assertTrue(group["contrary"][0]["left"]["id"])
        self.assertEqual(profile["authorization"]["status"], "authorized")
        self.api(self.base + "/members", dict(actor="externo", role="reviewer", reason="Revisar suficiencia"))
        reviewed = self.api(url + "/sufficiency", dict(subject=hypothesis, version=3, status="insufficient",
                                                      reason="Buscar contraste adicional."), actor="externo")
        self.assertEqual(reviewed["sufficiency"]["reviewer"], "externo")
        self.assertEqual(reviewed["authorization"], profile["authorization"])

    def test_all_uncertainties_preserve_scope_reasons_and_review_conditions(self):
        item = self.obj("concept", "Una categoría heterogénea")
        entries = [dict(kind=kind, justification="Justificación " + kind, consequences="Acotar la inferencia",
                        operations=["OP17"], review_conditions=["Reexaminar tras nueva evidencia"])
                   for kind in sorted(UNCERTAINTIES)]
        data = dict(subject=item, operational_status="under_review", perspectives=["Reconocimiento"],
                    scope=dict(social="Jóvenes", territorial="Comuna A", temporal="2022–2025"),
                    uncertainties=entries, alternatives=["Lectura temporal"])
        profile = self.api(self.base + "/epistemic", data)
        self.assertEqual({entry["kind"] for entry in profile["uncertainties"]}, UNCERTAINTIES)
        self.assertTrue(all(entry["subject"]["id"] == item["id"] and entry["operations"] == ["OP17"]
                            for entry in profile["uncertainties"]))
        self.assertEqual((profile["epistemological_status"], profile["authorization"]["status"]),
                         ("concept", "exploratory"))
        self.assertEqual(profile["scope"]["temporal"], "2022–2025")
        self.reject(400, "/epistemic", dict(subject=item, version=1, uncertainties=[dict(kind="contingency")]))
        self.obj("concept", "Categoría acotada", id=item["id"], version=1)
        alerts = [row for row in self.api(self.base)["activity"] if row["kind"] == "epistemic.review_required"]
        self.assertEqual(len(alerts[-1]["uncertainty_conditions"]), 8)

    def test_two_observers_and_an_explicit_versioned_second_order_frame(self):
        subject = self.obj("claim", "Condiciones de trabajo")
        payload = dict(text="Una observación situada", observed=subject, context="Entrevista",
                       perspective="Experiencia laboral", selection=["Trayectoria"], categories=["Trabajo"],
                       excluded=["Traslado"], limitations=["Una entrevista"])
        a = self.api(self.base + "/observations", dict(payload, observer=dict(kind="social_actor", name="Participante A"),
                                                       distinctions=["Estabilidad y continuidad"]))
        b = self.api(self.base + "/observations", dict(payload, observer=dict(kind="institution", name="Archivo"),
                                                       distinctions=["Formalidad e informalidad"]))
        self.assertNotEqual(a["observation_frame"]["distinctions"], b["observation_frame"]["distinctions"])
        second = self.api(self.base + "/observations", dict(
            payload, observed=a, refs=[b], observer=dict(kind="researcher", name="Investigadora"),
            distinctions=["Escala subjetiva e institucional"], blind_spots=["Trabajo de cuidados por examinar"]))
        frame = second["observation_frame"]
        self.assertEqual((frame["order"], frame["observed"]["id"], frame["observed"]["version"]), (2, a["id"], 1))
        self.assertEqual(frame["blind_spots"][0]["state"], "proposed")
        self.reject(409, "/objects", dict(id=second["id"], kind="observation", text="Omitir marco", version=1))
        self.reject(400, "/observations", dict(payload, observed=a, distinctions=["Contraste"],
                                                observer=dict(kind="agent", name="analyst")))
        question = self.obj("question", "¿Qué se puede observar?")
        task = self.api(self.base + "/cognitive", dict(subject=question, objective="Explorar el registro"))
        run = self.api(self.base + f"/tasks/{task['id']}/run", dict(propose=False))
        reported = self.api(self.base + "/observations", dict(payload, observed=question, distinctions=["Alcance"],
            observer=dict(kind="agent", name="analyst", run=run)))
        self.assertEqual(reported["observation_frame"]["origin"], "simulation")
        self.assertTrue(reported["simulation_in_foundation"])

    def test_typed_feedback_proposed_causality_and_preservation_plan(self):
        case = self.obj("concept", "Oportunidades")
        other = self.obj("claim", "Trayectoria")
        original_tasks = self.api(self.base)["tasks"]
        details = dict(rationale="Una hipótesis situada", scope=dict(temporal="Desde t hasta t+1",
                                                                   territorial="Comuna y región"))
        for kind in ("hypothetical_influence", "interdependence", "enabling_condition", "constraining_condition",
                     "proposed_mechanism", "feedback", "multiscale", "temporal_dependency", "emergence"):
            left, right = (other, case) if kind == "feedback" else (case, other)
            relation = self.api(self.base + "/links", dict(kind=kind, left=left, right=right, complexity=details))
            self.assertEqual(relation["complexity"]["statute"], "hypothetical")
        relation = self.api(self.base + "/links", dict(kind="hypothetical_influence", left=case, right=other, complexity=details))
        accepted = self.api(self.base + f"/links/{relation['id']}/review", dict(version=1, action="accept", reason="Hipótesis pertinente"))
        self.assertEqual((accepted["state"], accepted["complexity"]["statute"]), ("accepted", "hypothetical"))
        self.reject(400, "/links", dict(kind="feedback", left=case, right=other, complexity=dict(rationale="Sin tiempo")))
        self.api(self.base + "/epistemic", dict(subject=case, scope=dict(social="Jóvenes"), alternatives=["Otra lectura"],
            uncertainties=[dict(kind="contingency", justification="Cambios por territorio", consequences="Reducir alcance",
                                operations=["OP17"], review_conditions=["Si cambia la política"])]))
        plan = self.api(self.base + "/complexity/recommend", dict(subject=case, inputs=[other], purpose="Examinar el contraste"))
        self.assertEqual(plan["selected"]["movement"], "preserve")
        self.assertEqual({item["movement"] for item in plan["candidates"]}, set(MOVEMENTS))
        self.assertTrue(all(all(item[key] for key in ("purpose", "inputs", "consequences", "stop"))
                            for item in plan["candidates"]))
        route = f"/complexity/{plan['id']}/archive"
        self.reject(409, route, dict(version=1, movement="preserve", reason="Ocultar divergencia"))
        archived = self.api(self.base + route, dict(version=1, movement="reduce", reason="Prioridad posterior"))
        self.assertEqual(archived["focus"], plan["focus"])
        abstained = self.api(self.base + "/complexity/recommend", dict(subject=case, purpose="Sin más insumos", abstain=True))
        state = self.api(self.base)
        self.assertEqual(abstained["state"], "abstained")
        self.assertEqual(state["tasks"], original_tasks)
        self.assertEqual(state["events"], [])

    def test_knowledge_event_mappings_keep_existing_types(self):
        subject = self.obj("observation", "Insumo para revisión")
        for advance, kind in ADVANCE_TYPES.items():
            payload = dict(title=advance, transformation="Cambio propuesto", argument="Sujeto a contraste",
                           refs=[subject], complexity_advances=[advance])
            event = self.api(self.base + "/events", payload)
            self.assertEqual((event["types"], event["state"]), ([kind], "proposed"))
            self.assertEqual(event["complexity_advances"], [advance])
        self.reject(400, "/events", dict(payload, types=["AV99"]))

    def test_optional_calibration_unknown_and_configurations_are_separate(self):
        item = self.obj("observation", "Caso documentado")
        original = self.api(self.base + "/epistemic", dict(subject=item))
        anchors = [dict(value=1, membership=0, rationale="Sin pertenencia demostrativa"),
                   dict(value=9, membership=1, rationale="Pertenencia plena demostrativa")]
        definition = dict(name="Conjunto mínimo", definition="Medida de ejercicio", criteria="Anclajes convenidos", anchors=anchors)
        model = self.api(self.base + "/fuzzy_sets", definition)
        self.reject(400, "/fuzzy_sets", dict(definition, anchors=anchors[::-1]))
        payload = dict(set=model, case=item, refs=[item], procedure="Interpolación lineal")
        unknown = self.api(self.base + "/memberships", payload)
        assessed = self.api(self.base + "/memberships", dict(payload, value=3))
        self.assertIsNone(unknown["membership"])
        self.assertEqual((assessed["membership"], assessed["mode"], assessed["state"]), (0.25, "demonstration", "pending_review"))
        self.api(self.base + f"/memberships/{assessed['id']}/review",
                 dict(version=1, action="accept", reason="Aritmética revisada para demostración"))
        config = self.api(self.base + "/configurations", dict(
            case=item, conditions=[item], outcome=item, rationale="Escenario exploratorio",
            pathways=[dict(conditions=[item], rationale="Trayectoria a contrastar")],
            propositions=[dict(kind="equifinality", rationale="Pueden existir otras trayectorias")]))
        self.assertEqual(config["status"], "hypothetical")
        self.assertEqual(self.api(self.base)["epistemic"], [original])
