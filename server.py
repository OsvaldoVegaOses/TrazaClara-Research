import argparse
import hmac
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from evidence import Evidence
from operations import CATALOG, Operations
from orchestrator import ResearchOrchestrator
from pilot import seed
from research import Problem, Research

ROOT = Path(__file__).resolve().parent
ASSETS = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/style.css": ("style.css", "text/css")}


def create_server(research, users, port=8765):
    orchestrator = ResearchOrchestrator(research)
    evidence = Evidence(research)
    operations = Operations(research)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send(self, status, content, kind="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", kind + "; charset=utf-8")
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
                return r.project(db, actor, data.get("title"), data.get("subtitle", ""))
            project = parts[3]
            r.access(db, project, actor)
            tail = parts[4:]
            if reading and not tail:
                return dict(project=r.get(db, "projects", project, project), catalog=list(CATALOG.values()), **{
                    table: r.rows(db, table, project)
                    for table in ("objects", "events", "links", "decisions", "activity", "runs", "tasks",
                                  "profiles", "assessments", "triangulations", "operations")})
            if reading and len(tail) == 3 and tail[0] == "objects" and tail[2] == "lineage":
                return operations.lineage(db, project, tail[1])
            if not reading:
                if tail == ["objects"]:
                    item = r.object(db, project, actor, data)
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
                if len(tail) == 3 and tail[0] == "tasks" and tail[2] == "run":
                    return orchestrator.run(db, project, actor, tail[1], data.get("propose") is True)
            raise Problem("Ruta inexistente.", 404)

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
            data = {}
            if self.command == "POST":
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 262144:
                    raise Problem("Tamaño de solicitud inválido.", 413)
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise Problem("Se requiere un objeto JSON.")
            with research.transaction() as db:
                result = self.route(db, actor, path.rstrip("/").split("/"), data)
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
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    users = json.loads(os.getenv("TRAZACLARA_USERS", "{}"))
    if not isinstance(users, dict):
        parser.error("TRAZACLARA_USERS debe ser un objeto JSON.")
    if os.getenv("TRAZACLARA_TOKEN"):
        users["investigador"] = os.environ["TRAZACLARA_TOKEN"]
    if (not users or any(not name or name.startswith("agent:") or not isinstance(token, str) or len(token) < 32
                         for name, token in users.items()) or len(set(users.values())) != len(users)):
        parser.error("Configure identidades humanas con tokens distintos de 32 caracteres como mínimo.")
    research = Research(os.getenv("TRAZACLARA_DB", str(ROOT / "trazaclara.sqlite3")))
    if args.seed:
        seed(research, next(iter(users)))
    with create_server(research, users, args.port) as server:
        print(f"TrazaClara Research · http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
