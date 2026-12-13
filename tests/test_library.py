import json
import unittest
from hashlib import sha256
from io import BytesIO
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from documents import Documents
from test_flow import HTTPFixture, USERS


def pdf_fixture(*, outline=False):
    writer = PdfWriter()
    writer.add_metadata({"/Title": "Estudio PDF de prueba"})
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                             NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})
    for text in (b"Primer hallazgo.", b"Segundo hallazgo."):
        page = writer.add_blank_page(612, 792)
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
        })
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 25 720 Td (" + text + b") Tj ET")
        page[NameObject("/Contents")] = writer._add_object(stream)
    if outline:
        parent = writer.add_outline_item(title="Capítulo de resultados", page_number=0)
        writer.add_outline_item(title="Tabla de hallazgos", page_number=1, parent=parent)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def docx_fixture():
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        archive.writestr("word/document.xml", """<w:document
            xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>
            <w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Hallazgos</w:t></w:r></w:p>
            <w:p><w:r><w:t>Segundo hallazgo.</w:t></w:r></w:p></w:body></w:document>""")
        archive.writestr("docProps/core.xml", """<cp:coreProperties
            xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
            xmlns:dc="http://purl.org/dc/elements/1.1/">
            <dc:title>Estudio DOCX de prueba</dc:title><dc:creator>Autor local</dc:creator></cp:coreProperties>""")
    return output.getvalue()


class Library(HTTPFixture, unittest.TestCase):
    def start(self, **options):
        self.data_dir = self.path.parent / "store"
        super().start(data_dir=self.data_dir, **options)

    def upload(self, base, name, raw, data=None, actor="investigadora"):
        boundary = "biblioteca-prueba-4a9c"
        metadata = json.dumps(data if data is not None else {"rights": "Texto sintético."}).encode()
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"metadata\"\r\n\r\n".encode()
                + metadata
                + f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{name}\"\r\n"
                  f"Content-Type: application/octet-stream\r\n\r\n".encode()
                + raw + f"\r\n--{boundary}--\r\n".encode())
        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
        if actor:
            headers["Authorization"] = "Bearer " + USERS[actor]
        url = f"http://127.0.0.1:{self.server.server_port}{base}/documents/import"
        with urlopen(Request(url, body, headers), timeout=10) as response:
            return json.load(response)

    def test_formats_catalog_hash_download_and_persistence(self):
        files = [
            ("estudio.pdf", pdf_fixture(), "page-2", "Página 2", "Estudio PDF de prueba"),
            ("estudio.docx", docx_fixture(), "paragraph-2", "Hallazgos · párrafo 2", "Estudio DOCX de prueba"),
            ("síntesis.txt", "Primer hallazgo.\n\nSegundo hallazgo.".encode(), "line-3", "Línea 3", "síntesis"),
        ]
        paths = []
        for name, raw, location, label, title in files:
            with self.subTest(name=name):
                captured = self.upload(self.base, name, raw)
                base = f"{self.base}/documents/{captured['id']}"
                paths.append(base)
                digest = sha256(raw).hexdigest()
                self.assertEqual((captured["original_sha256"], captured["title"], captured["state"], captured["version"]),
                                 (digest, title, "captured", 1))
                self.assertNotIn("text", captured)
                self.assertEqual(self.api(base + "?version=1")["locations"][-1],
                                 dict(id=location, label=label, text="Segundo hallazgo."))
                local = self.data_dir / "biblioteca" / "originales" / "sha256" / digest[:2] / digest
                self.assertEqual(local.read_bytes(), raw)
                with self.request(base + "/original?version=1") as response:
                    self.assertEqual(response.read(), raw)
                    self.assertIn("attachment", response.headers["Content-Disposition"])
                with self.assertRaises(HTTPError) as error:
                    self.api(base + "?version=2")
                self.assertEqual(error.exception.code, 404)
                duplicate = self.upload(self.base, f"duplicado.{name.rsplit('.', 1)[-1]}", raw)
                self.assertEqual((duplicate["id"], duplicate["duplicate"]), (captured["id"], True))
        detail = self.api(self.base)
        self.assertEqual(len(detail["documents"]), 3)
        self.assertEqual([row["provenance"] for row in detail["objects"]], ["external_pending"] * 3)
        self.assertEqual(detail["objects"][1]["bibliography"]["authors"], ["Autor local"])
        self.assertEqual((detail["events"], detail["links"], detail["tasks"], detail["runs"]), ([], [], [], []))
        self.stop()
        self.start()
        self.assertEqual([self.api(path)["locations"][-1]["text"] for path in paths], ["Segundo hallazgo."] * 3)

    def test_inbox_permissions_shared_bytes_and_scope(self):
        inbox = self.data_dir / "biblioteca" / "00_entrada"
        own = inbox / self.project
        self.assertEqual(self.api(self.base + "/documents/inbox"), {"directory": str(own), "files": []})
        content = b"Material sintetico alojado en la entrada."
        (own / "archivo.txt").write_bytes(content)
        (inbox / "inbox-general.txt").write_bytes(content)
        other = "/api/projects/" + self.api("/api/projects", {"title": "Otro"}, actor="externo")["id"]
        self.assertEqual(self.api(other + "/documents/inbox", actor="externo")["files"], [])
        self.assertEqual(self.api(self.base + "/documents/inbox")["files"], ["archivo.txt"])
        with self.assertRaises(HTTPError) as error:
            self.api(self.base + "/documents/import-inbox", {"filename": "../inbox-general.txt", "rights": "Propio"})
        self.assertEqual(error.exception.code, 400)
        first = self.api(self.base + "/documents/import-inbox", {"filename": "archivo.txt", "rights": "Propio"})
        second = self.upload(other, "archivo.txt", content, actor="externo")
        self.assertEqual(first["original_sha256"], second["original_sha256"])
        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual((own / "archivo.txt").read_bytes(), content)
        originals = self.data_dir / "biblioteca" / "originales" / "sha256"
        self.assertEqual(len(list(originals.glob("*/*"))), 1)
        doc = self.base + "/documents/" + first["id"]
        for path in (doc, doc + "/original", self.base + "/documents/inbox"):
            with self.assertRaises(HTTPError) as error:
                self.request(path, actor="externo")
            self.assertEqual(error.exception.code, 404)
        with self.assertRaises(HTTPError) as error:
            self.upload(self.base, "archivo.txt", content, actor=None)
        self.assertEqual(error.exception.code, 401)
        self.api(self.base + "/members", {"actor": "externo", "role": "reviewer", "reason": "Prueba de acceso"})
        with self.request(doc + "/original", actor="externo") as response:
            self.assertEqual(response.read(), content)
        for request in (lambda: self.api(self.base + "/documents/inbox", actor="externo"),
                        lambda: self.upload(self.base, "archivo.txt", content, actor="externo")):
            with self.assertRaises(HTTPError) as error:
                request()
            self.assertEqual(error.exception.code, 403)

    def test_single_identity_inbox_accepts_files_in_reception_root(self):
        service = Documents(self.research, data_dir=self.data_dir, shared_inbox=True)
        with self.research.transaction(write=False) as db:
            inbox = service.inbox(db, self.project, "investigadora")
        path = self.data_dir / "biblioteca" / "00_entrada" / "archivo.txt"
        self.assertEqual(inbox["directory"], str(path.parent))
        path.write_bytes(b"Documento de la entrada general.")
        capture = service.import_inbox(self.project, "investigadora", {"filename": path.name, "rights": "Propio"})
        self.assertEqual(capture["received_via"], "inbox")

    def test_document_passage_summary_interpretation_and_operation_are_separate(self):
        captured = self.upload(self.base, "ensayo.pdf", pdf_fixture(),
                               {"rights": "Propio", "title": "Ensayo", "authors": "Investigadora de prueba",
                                "year": "2026", "doi": "https://doi.org/10.1234/ejemplo"})
        summary = self.api(self.base + "/documents/manual", {"source": captured["source"], "level": "abstract",
                           "text": "Resumen redactado por la investigadora.", "locator": "Ficha", "rights": "Propio"})
        self.assertNotEqual(summary["id"], captured["id"])
        question = self.obj("question", "¿Qué caracteriza el hallazgo registrado?")
        path = self.base + "/documents/passage"
        payload = dict(document=captured["id"], version=1, location="page-2", excerpt="Segundo hallazgo.",
                       subjects=[{"id": question["id"], "version": 1}], consulted=True)
        for invalid in ({"location": "page-1"}, {"consulted": False}, {"location": None}):
            with self.assertRaises(HTTPError) as error:
                self.api(path, dict(payload, **invalid))
            self.assertEqual(error.exception.code, 400)
        passage = self.api(path, payload)
        self.assertEqual(passage["provenance"], "external_pending")
        self.assertEqual((passage["documentary"]["locator"], passage["documentary"]["location"]), ("Página 2", "page-2"))
        self.assertEqual([ref["id"] for ref in passage["refs"]], [captured["source"]["id"], question["id"]])
        ref = {"id": passage["id"], "version": 1}
        note = self.api(self.base + "/documents/interpretation", {"passage": ref, "text": "Lectura analítica humana."})
        operation = self.api(self.base + "/operations", {"operation": "OP08", "inputs": [ref],
                             "objective": "Interpretar un pasaje.", "technique": "Lectura localizada."})
        self.assertEqual((operation["state"], operation["inputs"][0]["id"]), ("proposed", passage["id"]))
        self.assertEqual((note["kind"], note["refs"][0]["id"], note["classification"]["level"]),
                         ("memo", passage["id"], "analytical_interpretation"))
        detail = self.api(self.base)
        self.assertEqual((detail["tasks"], detail["runs"], detail["events"]), ([], [], []))
        self.assertEqual(detail["objects"][0]["bibliography"]["doi"], "10.1234/ejemplo")

    def test_blank_pdf_preserved_without_fabricated_text(self):
        writer = PdfWriter()
        writer.add_blank_page(612, 792)
        stream = BytesIO()
        writer.write(stream)
        captured = self.upload(self.base, "sin-texto.pdf", stream.getvalue())
        details = self.api(self.base + "/documents/" + captured["id"])
        self.assertEqual((details["extraction_status"], details["text"]), ("unavailable", ""))
        self.assertEqual(details["locations"], [dict(id="page-1", label="Página 1", text="")])

    def test_pdf_outline_supplies_chapter_locator_to_consulted_passage(self):
        captured = self.upload(self.base, "capitulos.pdf", pdf_fixture(outline=True))
        document = self.api(self.base + "/documents/" + captured["id"] + "?version=1")
        self.assertEqual([item["label"] for item in document["locations"]], [
            "Página 1 · Capítulo de resultados", "Página 2 · Capítulo de resultados",
        ])
        passage = self.api(self.base + "/documents/passage", {
            "document": captured["id"], "version": 1, "location": "page-2",
            "excerpt": "Segundo hallazgo.", "consulted": True,
        })
        self.assertEqual(passage["documentary"]["locator"], "Página 2 · Capítulo de resultados")
        self.assertEqual(passage["documentary"]["version"], 1)

    def test_documentary_admission_requires_publication_and_verified_source_version(self):
        question = self.obj("question", "¿Qué consigna el formulario?")
        source = self.obj("source", "Formulario ficticio")
        self.api(self.base + "/charter", dict(
            purpose="Revisar el formulario", questions=[question], scope="Ensayo", epistemology="Interpretativa",
            methodology="Lectura", ethics="Ficticio", review="Humana", reason="Ensayo",
            policy=dict(level="AU1", catalogs=["crossref"])))
        cycle = self.api(self.base + "/cycles", dict(trigger=question))
        assess = self.base + f"/cycles/{cycle['id']}/assess"
        excerpt = "El formulario consigna una renuncia."
        fields = dict(source=source, level="full_text", locator="Línea 1", rights="Prueba", text_origin="publication")

        def capture(ref, origin="publication", text=excerpt):
            return self.api(self.base + "/documents/manual", dict(fields, source=ref, text=text, text_origin=origin))

        def uploaded(ref):
            return self.upload(self.base, "formulario.txt", excerpt.encode(),
                               dict(source=ref, rights=fields["rights"], text_origin="publication"))

        def cite(document, text=excerpt):
            return self.api(self.base + "/documents/passage", dict(
                document=document["id"], version=document["version"], excerpt=text, locator="Línea 1",
                location="line-1", subjects=[question], consulted=True))

        imported = uploaded(source)
        manual = capture(source)
        pending = [cite(manual), cite(imported)]
        for item, origin in zip(pending, ("human_import", "local_file")):
            self.assertEqual(item["provenance"], "external_pending")
            self.assertEqual(item["documentary"]["origin"], origin)
            self.assertTrue(item["documentary"]["literal_match"])
            self.assertFalse(item["documentary"]["source_verified"])

        legacy_capture = {key: value for key, value in manual.items() if key != "text_origin"}
        legacy_info = {key: value for key, value in pending[0]["documentary"].items()
                       if key not in {"origin", "text_origin", "source_verified", "literal_match", "text_author"}}
        with self.research.transaction() as db:
            historical = self.research.put(db, "documents", self.project, "investigadora", legacy_capture)
            historical_passage = self.research.put(db, "objects", self.project, "investigadora", dict(
                pending[0], provenance="external_verified", documentary=dict(legacy_info, document=historical["id"])))

        verified = self.api(self.base + "/objects", dict(kind="source", id=source["id"], version=1,
                            text=source["text"], verification="Editorial y edición confirmadas en el original."))
        positive_document = uploaded(verified)
        self.assertNotEqual(positive_document["id"], imported["id"])
        self.assertEqual(positive_document["original_sha256"], imported["original_sha256"])
        positives = [cite(capture(verified)), cite(positive_document)]
        own = "Mi lectura es que la decisión fue libre."
        summary = cite(capture(verified, "researcher_summary", own), own)
        self.assertEqual((summary["provenance"], summary["documentary"]["text_author"]), ("internal", "investigadora"))
        self.assertTrue(summary["documentary"]["source_verified"])
        memo = self.api(self.base + "/documents/interpretation", dict(passage=summary, text="Examinar el supuesto."))
        self.assertEqual(memo["refs"][0]["id"], summary["id"])
        for item in [*pending, summary, historical_passage]:
            with self.assertRaises(HTTPError) as error:
                self.api(assess, dict(version=cycle["version"], passages=[item], purpose="Distinguir registro y lectura."))
            self.assertEqual(error.exception.code, 400)
        for item in positives:
            self.assertEqual(item["provenance"], "external_verified")
        assessed = self.api(assess, dict(version=cycle["version"], passages=positives, purpose="Leer el registro."))
        self.assertIn("OP01", [item["operation"] for item in assessed["analysis_candidates"]])
        state = self.api(self.base)
        self.assertIn(historical_passage, state["objects"])
        self.assertEqual((state["runs"], state["events"]), ([], []))

    def test_manual_recapture_preserves_metadata_and_pinned_citation(self):
        source = self.obj("source", "Documento ficticio pendiente")
        path = self.base + "/documents/manual"
        fields = dict(source=source, level="full_text", text="Registro común.", locator="Línea 1",
                      rights="Material propio", text_origin="publication")
        original = self.api(path, fields)
        passage = self.api(self.base + "/documents/passage", dict(
            document=original["id"], version=original["version"], excerpt=fields["text"],
            locator=fields["locator"], consulted=True))
        changed = dict(fields, locator="Línea 7", rights="Solo uso interno")
        recapture = self.api(path, changed)
        self.assertNotEqual(original["id"], recapture["id"])
        self.assertEqual(original["sha256"], recapture["sha256"])
        self.assertEqual(self.api(path, changed), dict(recapture, duplicate=True))
        pinned = passage["documentary"]
        prior = self.api(self.base + f"/documents/{pinned['document']}?version={pinned['version']}")
        self.assertEqual((prior["locator"], prior["rights"]), ("Línea 1", "Material propio"))
        self.assertEqual((recapture["locator"], recapture["rights"]), ("Línea 7", "Solo uso interno"))

