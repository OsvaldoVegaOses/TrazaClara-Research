import argparse
import hmac
import json
import os
import re
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit
from uuid import NAMESPACE_URL, uuid5

from evidence import Evidence
from bibliography import Bibliography, fetch_catalog
import calibration
import complexity
from documents import Documents, fetch_open_work
from document_repository import DocumentRepository, MAX_FILE_BYTES
from epistemic import observe, profile as epistemic_profile
from experimental import EXPERIMENT, ExperimentalExecution
from experimental_review import ExperimentalReview
from operations import CATALOG, Operations
from orchestrator import ResearchOrchestrator
from pilot import seed
from research import Problem, Research, required
import review_queue
import memory_review
from vee001 import load_vee001

ROOT = Path(__file__).resolve().parent
ASSETS = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/style.css": ("style.css", "text/css")}


def create_server(research, users, port=8765, *, adapter=None, catalog_fetch=fetch_catalog,
                  document_fetch=fetch_open_work, experiment=None, data_dir=None):
    orchestrator = ResearchOrchestrator(research, adapter)
    evidence = Evidence(research)
    operations = Operations(research)
    adaptive = orchestrator.adaptive
    bibliography = Bibliography(research, catalog_fetch)
    documents = Documents(research, document_fetch, data_dir=data_dir, shared_inbox=len(users) == 1)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send(self, status, content, kind="application/json", *, attachment=None):
            self.send_response(status)
            self.send_header("Content-Type", kind if attachment else kind + "; charset=utf-8")
            if attachment:
                self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(attachment, safe=""))
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(content)

        def route(self, db, actor, parts, data):
            r = research
            if parts[:3] != ["", "api", "projects"]:
                raise Problem("Ruta inexistente.", 404)
            reading = self.command == "GET"
            if len(parts) == 3:
                if reading:
                    return [row for row in r.rows(db, "projects")
                            if db.execute("SELECT 1 FROM members WHERE project=? AND actor=?",
                                          (row["id"], actor)).fetchone()]
                def create_project():
                    return r.project(db, actor, data.get("title"), data.get("subtitle", ""))
                return (r.create_once(db, actor, "", "projects", data, create_project)
                        if "request_id" in data else create_project())
            project = parts[3]
            role = r.access(db, project, actor)
            tail = parts[4:]
            if not reading and tail == ["memory", "op01", "pair"]:
                return memory_review.prepare_pair(r, db, project, actor, data)
            if tail == ["memory", "op01"]:
                r.access(db, project, actor, "review")
                return (memory_review.packet(r, db, project, actor) if reading else
                        memory_review.save(r, db, project, actor, data))
            if tail[:2] == ["experiments", EXPERIMENT]:
                return self.experimental_route(db, project, actor, tail[2:], data, reading)
            if reading and not tail:
                data = {
                    table: r.rows(db, table, project)
                    for table in ("objects", "events", "links", "decisions", "activity", "runs", "tasks",
                                  "profiles", "assessments", "triangulations", "operations",
                                  "epistemic", "charters", "cycles", "bibliography",
                                  "complexity_plans", "fuzzy_sets", "memberships", "configurations")}
                data["documents"] = [{k: v for k, v in item.items() if k != "text"}
                                     for item in r.rows(db, "documents", project)]
                data["documentary_status"] = [r.documentary_status(db, project, item)
                                              for item in data["objects"] if item.get("documentary")]
                data["review_queue"] = review_queue.inbox(r, db, project) if role in {"owner", "reviewer"} else []
                return dict(project=r.get(db, "projects", project, project), catalog=list(CATALOG.values()),
                            role=role, document_repository=True,
                            object_status=r.object_status(data["objects"], data["events"], data["links"]), **data)
            if reading and len(tail) == 3 and tail[0] == "objects" and tail[2] == "lineage":
                return operations.lineage(db, project, tail[1])
            if reading and tail == ["documents", "inbox"]:
                return documents.inbox(db, project, actor)
            if reading and len(tail) == 2 and tail[0] == "documents":
                return documents.read(db, project, tail[1], self.document_version())
            if reading and tail == ["review"]:
                r.access(db, project, actor, "review")
                return review_queue.inbox(r, db, project)
            if not reading:
                if tail == ["charter"]:
                    return adaptive.charter(db, project, actor, data)
                if tail == ["cycles"]:
                    return adaptive.diagnose(db, project, actor, data)
                if len(tail) == 3 and tail[0] == "cycles" and tail[2] == "assess":
                    return adaptive.assess_sources(db, project, actor, tail[1], data)
                if len(tail) == 3 and tail[0] == "cycles" and tail[2] == "prepare":
                    return adaptive.queue_cognitive(db, project, actor, tail[1], data, orchestrator)
                if len(tail) == 3 and tail[0] == "cycles" and tail[2] == "decide":
                    return adaptive.decide(db, project, actor, tail[1], data)
                if len(tail) == 3 and tail[0] == "cycles" and tail[2] == "plan":
                    return adaptive.revise_plan(db, project, actor, tail[1], data)
                if len(tail) == 3 and tail[0] == "cycles" and tail[2] == "evaluate":
                    return adaptive.evaluate(db, project, actor, tail[1], data)
                if len(tail) == 3 and tail[0] == "runs" and tail[2] == "review":
                    r.access(db, project, actor, "review")
                    return review_queue.review_run(r, db, project, actor, tail[1], data)
                if tail == ["cognitive"]:
                    return orchestrator.select_cognitive(db, project, actor, data)
                if tail == ["cognitive", "preview"]:
                    return orchestrator.preview(db, project, actor, data)
                if tail == ["complexity", "recommend"]:
                    return orchestrator.recommend_operation(db, project, actor, data, complexity=True)
                if tail == ["epistemic", "sufficiency"]:
                    r.access(db, project, actor, "review")
                    return epistemic_profile(r, db, project, actor, dict(
                        subject=data.get("subject"), version=data.get("version"),
                        sufficiency=dict(status=data.get("status"), reason=data.get("reason"))))
                if len(tail) == 3 and tail[0] == "complexity" and tail[2] == "archive":
                    return complexity.archive(r, db, project, actor, tail[1], data)
                if tail == ["bibliography", "register"]:
                    return bibliography.register(db, project, actor, data)
                if tail == ["documents", "manual"]:
                    return documents.manual(db, project, actor, data)
                if tail == ["documents", "passage"]:
                    return documents.passage(db, project, actor, data)
                if tail == ["documents", "interpretation"]:
                    return documents.interpretation(db, project, actor, data)
                if tail == ["members"]:
                    r.access(db, project, actor, "govern")
                    member, new_role = required(data.get("actor")), required(data.get("role"))
                    if member not in users or member == actor or new_role not in {"researcher", "reviewer"}:
                        raise Problem("Seleccione una identidad configurada y un rol asignable.")
                    db.execute("INSERT INTO members(project,actor,role) VALUES(?,?,?) "
                               "ON CONFLICT(project,actor) DO UPDATE SET role=excluded.role", (project, member, new_role))
                    return r.audit(db, project, actor, "project.member_role", member=member, role=new_role,
                                   reason=required(data.get("reason")))
                reviewing = (len(tail) == 3 and (tail[2] == "review" or
                    (tail[0] in {"operations", "triangulations"} and tail[2] == "transition"
                     and data.get("action") in {"accept", "reject", "approve", "abstain", "revise"})))
                r.access(db, project, actor, "review" if reviewing else "contribute")
                if tail == ["epistemic"]:
                    return epistemic_profile(r, db, project, actor, data)
                if tail == ["observations"]:
                    return observe(r, db, project, actor, data)
                if tail == ["fuzzy_sets"]:
                    return calibration.definition(r, db, project, actor, data)
                if tail == ["memberships"]:
                    return calibration.assess(r, db, project, actor, data)
                if len(tail) == 3 and tail[0] == "memberships" and tail[2] == "review":
                    return calibration.review(r, db, project, actor, tail[1], data)
                if tail == ["configurations"]:
                    return complexity.configuration(r, db, project, actor, data)
                if tail == ["objects"]:
                    if "request_id" in data:
                        if (data.get("kind") not in ("question", "memo")
                                or {"id", "version", "capture_request"} & data.keys()):
                            raise Problem("La clave de creación se admite para preguntas y memos nuevos.")
                        def create_entry():
                            item = r.object(db, project, actor, data)
                            orchestrator.on_object_registered(db, project, actor, item)
                            return item
                        return r.create_once(db, actor, project, "objects", data, create_entry)
                    source_id = None
                    if "capture_request" in data:
                        request = required(data["capture_request"])
                        if (set(data) != {"kind", "text", "capture_request"} or data["kind"] != "source"
                                or not re.fullmatch(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", request)):
                            raise Problem("La clave de captura solo se admite al registrar una fuente nueva.")
                        source_id = uuid5(NAMESPACE_URL, json.dumps(["trazaclara.source", project, actor, request])).hex
                        try:
                            original = r.get(db, "objects", project, source_id, 1)
                        except Problem as error:
                            if error.status != 404:
                                raise
                        else:
                            if original["kind"] != "source" or original["actor"] != actor or original["text"] != required(data["text"]):
                                raise Problem("La clave de captura ya corresponde a otra fuente.", 409)
                            return original
                    item = r.object(db, project, actor, data, new_id=source_id)
                    orchestrator.on_object_registered(db, project, actor, item)
                    return item
                if tail == ["events"]:
                    data.pop("origin", None)
                    data.pop("operation", None)
                    return r.event(db, project, actor, data)
                if tail == ["links"]:
                    return r.link(db, project, actor, data)
                if tail == ["profiles"]:
                    return evidence.profile(db, project, actor, data)
                if tail == ["operations"]:
                    return operations.create(db, project, actor, data)
                if tail == ["operations", "recommend"]:
                    return orchestrator.recommend_operation(db, project, actor, data)
                if tail == ["operations", "simulate"]:
                    return orchestrator.simulate_operation(db, project, actor, data)
                if len(tail) == 3 and tail[0] == "operations" and tail[2] == "transition":
                    return operations.transition(db, project, actor, tail[1], data)
                if tail == ["assessments"]:
                    return evidence.assess(db, project, actor, data)
                if len(tail) == 3 and tail[0] == "assessments" and tail[2] == "record":
                    return evidence.assess(db, project, actor, data, tail[1])
                if tail == ["triangulations"]:
                    return evidence.propose(db, project, actor, data)
                if len(tail) == 3 and tail[0] == "triangulations":
                    if tail[2] == "transition":
                        return evidence.transition(db, project, actor, tail[1], data)
                    if tail[2] == "derive":
                        return evidence.derive(db, project, actor, tail[1], data)
                    if tail[2] == "assist":
                        return orchestrator.assist_triangulation(db, project, actor, tail[1], data.get("version"))
                if len(tail) == 3 and tail[0] == "links" and tail[2] == "review":
                    return r.review_link(db, project, actor, tail[1], data)
                if len(tail) == 3 and tail[0] == "events" and tail[2] == "review":
                    return r.review(db, project, actor, tail[1], data, human=True)
                if len(tail) == 3 and tail[0] == "objects" and tail[2] == "queue":
                    return orchestrator.enqueue(db, project, actor, r.get(db, "objects", project, tail[1]))
            raise Problem("Ruta inexistente.", 404)

        def experimental_route(self, db, project, actor, tail, data, reading):
            execution = experiment or ExperimentalExecution(research)
            review = ExperimentalReview(execution)
            if reading:
                if not tail:
                    return execution.status(db, project, actor)
                if tail == ["packet"]:
                    return review.packet(db, project, actor)
                if tail == ["evaluations"]:
                    return review.evaluations(db, project, actor)
                if tail == ["conditions"]:
                    return review.conditions(db, project, actor)
                if len(tail) == 2 and tail[1] == "result":
                    return execution.result(db, project, actor, tail[0])
            else:
                if tail == ["packet"] and not data:
                    return review.prepare(db, project, actor)
                if tail == ["reveal"]:
                    return review.reveal(db, project, actor, data)
                if len(tail) == 2 and tail[0] == "evaluations":
                    return review.submit(db, project, actor, tail[1], data)
                if len(tail) == 2 and tail[1] == "authorize":
                    return execution.authorize(db, project, actor, tail[0], data)
            raise Problem("Ruta experimental inexistente.", 404)

        def document_version(self):
            values = parse_qs(urlsplit(self.path).query, keep_blank_values=True).get("version")
            if values is None:
                return None
            if len(values) != 1 or not re.fullmatch(r"[1-9][0-9]{0,8}", values[0]):
                raise Problem("Versión documental inválida.")
            return int(values[0])

        def upload_document(self, project, actor):
            with research.transaction(write=False) as db:
                research.access(db, project, actor, "contribute")
            if self.headers.get_content_type() != "multipart/form-data":
                raise Problem("Envíe el archivo y sus metadatos mediante un formulario.", 415)
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_FILE_BYTES + 65536:
                raise Problem("El archivo o sus metadatos exceden el tamaño permitido.", 413)
            header = self.headers["Content-Type"]
            if "\r" in header or "\n" in header:
                raise Problem("Formulario documental inválido.")
            message = BytesParser(policy=policy.default).parsebytes(
                f"Content-Type: {header}\r\nMIME-Version: 1.0\r\n\r\n".encode("ascii") + self.rfile.read(size))
            parts = {}
            for part in message.iter_parts():
                key = part.get_param("name", header="content-disposition")
                if key not in {"file", "metadata"} or key in parts or part.is_multipart():
                    raise Problem("Formulario documental inválido.")
                parts[key] = part
            if message.defects or set(parts) != {"file", "metadata"}:
                raise Problem("El formulario requiere un archivo y sus metadatos.")
            metadata = parts["metadata"].get_payload(decode=True)
            if len(metadata) > 49152:
                raise Problem("Los metadatos exceden el tamaño permitido.", 413)
            data = json.loads(metadata)
            if not isinstance(data, dict):
                raise Problem("Se requieren metadatos documentales en formato JSON.")
            entry = parts["file"]
            return documents.import_file(project, actor, entry.get_filename(), entry.get_payload(decode=True), data)

        def handle_request(self):
            path = urlsplit(self.path).path
            if self.command == "GET" and path in ASSETS:
                file, content_type = ASSETS[path]
                self.send(200, (ROOT / "web" / file).read_bytes(), content_type)
                return
            supplied = self.headers.get("Authorization", "").encode()
            actor = next((name for name, token in users.items()
                          if hmac.compare_digest(supplied, ("Bearer " + token).encode())), None)
            if actor is None:
                raise Problem("Autenticación requerida.", 401)
            parts = path.rstrip("/").split("/")
            project_route = len(parts) >= 4 and parts[:3] == ["", "api", "projects"]
            if project_route and self.command == "POST" and parts[4:] == ["documents", "import"]:
                result = self.upload_document(parts[3], actor)
                self.send(200, json.dumps(result, ensure_ascii=False).encode())
                return
            if (project_route and self.command == "GET" and len(parts) == 7
                    and parts[4] == "documents" and parts[6] == "original"):
                with research.transaction(write=False) as db:
                    research.access(db, parts[3], actor)
                    record = research.get(db, "documents", parts[3], parts[5], self.document_version())
                content = documents.original(record)
                self.send(200, content, "application/octet-stream", attachment=record["filename"])
                return
            data = {}
            if self.command == "POST":
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 262144:
                    raise Problem("Tamaño de solicitud inválido.", 413)
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise Problem("Se requiere un objeto JSON.")
            if (self.command == "POST" and len(parts) == 7 and parts[:3] == ["", "api", "projects"]
                    and parts[4] == "tasks" and parts[6] == "run"):
                result = orchestrator.run(parts[3], actor, parts[5], data.get("propose") is True)
            elif (self.command == "POST" and len(parts) == 8 and parts[:3] == ["", "api", "projects"]
                  and parts[4:6] == ["experiments", EXPERIMENT] and parts[7] == "run"):
                if data:
                    raise Problem("La ejecución solo acepta la repetición previamente autorizada.")
                result = (experiment or ExperimentalExecution(research)).run(parts[3], actor, parts[6])
            elif (self.command == "POST" and len(parts) == 6 and parts[:3] == ["", "api", "projects"]
                  and parts[4:] == ["bibliography", "search"]):
                result = bibliography.search(parts[3], actor, data)
            elif (self.command == "POST" and len(parts) == 6 and parts[:3] == ["", "api", "projects"]
                  and parts[4:] == ["documents", "retrieve"]):
                result = documents.retrieve(parts[3], actor, data)
            elif project_route and self.command == "POST" and parts[4:] == ["documents", "import-inbox"]:
                result = documents.import_inbox(parts[3], actor, data)
            else:
                with research.transaction(write=self.command == "POST") as db:
                    result = self.route(db, actor, parts, data)
            self.send(200, json.dumps(result, ensure_ascii=False).encode())

        def dispatch(self):
            try:
                self.handle_request()
            except Problem as exc:
                self.send(exc.status, json.dumps({"error": str(exc)}).encode())
            except (ValueError, UnicodeError, RecursionError):
                self.send(400, b'{"error":"Solicitud invalida."}')

        do_GET = dispatch
        do_POST = dispatch

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", action="store_true")
    parser.add_argument("--seed-vee", action="store_true",
                        help="Carga la propuesta bibliográfica VEE-001 para revisión humana.")
    parser.add_argument("--port", type=int, default=8765)
    azure_config = parser.add_mutually_exclusive_group()
    azure_config.add_argument("--tce002-config", type=Path,
                              help="Archivo local de tarifa y autorizaciones exactas de TCE-002.")
    azure_config.add_argument("--tce-calibration-config", type=Path,
                              help="Permiso local de un solo uso para TCE-CAL-001.")
    parser.add_argument("--lrc001-config", type=Path,
                        help="Archivo local de aprobaciones independientes para LRC-001-A.")
    args = parser.parse_args()
    users = json.loads(os.getenv("TRAZACLARA_USERS", "{}"))
    if not isinstance(users, dict):
        parser.error("TRAZACLARA_USERS debe ser un objeto JSON.")
    if os.getenv("TRAZACLARA_TOKEN"):
        users["investigador"] = os.environ["TRAZACLARA_TOKEN"]
    if (not users or any(not name or name.startswith("agent:") or not isinstance(token, str) or len(token) < 32
                         for name, token in users.items()) or len(set(users.values())) != len(users)):
        parser.error("Configure identidades humanas con tokens distintos de 32 caracteres como mínimo.")
    adapter = None
    if args.tce002_config:
        from openai_transport import load_config

        try:
            adapter = load_config(args.tce002_config)
        except ValueError as exc:
            parser.error(str(exc))
    if args.tce_calibration_config:
        from tce_calibration import load_calibration

        if args.lrc001_config:
            parser.error("TCE-CAL-001 se ejecuta en una instancia sin configuración LRC-001-A.")
        try:
            adapter = load_calibration(args.tce_calibration_config)
        except ValueError as exc:
            parser.error(str(exc))
    research = Research(os.getenv("TRAZACLARA_DB", str(ROOT / "trazaclara.sqlite3")))
    experiment = None
    if args.lrc001_config:
        from experimental import load_execution_config

        try:
            experimental_adapter, budget = load_execution_config(args.lrc001_config)
            experiment = ExperimentalExecution(research, experimental_adapter, budget)
        except ValueError as exc:
            parser.error(str(exc))
    if args.seed_vee:
        load_vee001(research, next(iter(users)))
    elif args.seed:
        seed(research, next(iter(users)))
    data_dir = Path(os.getenv("TRAZACLARA_DATA_DIR") or ROOT / "data")
    try:
        DocumentRepository(data_dir).prepare()
    except (OSError, Problem):
        parser.error("No se pudo preparar la carpeta de entrada. Revise TRAZACLARA_DATA_DIR.")
    with create_server(research, users, args.port, adapter=adapter, experiment=experiment, data_dir=data_dir) as server:
        print(f"TrazaClara Research · http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
