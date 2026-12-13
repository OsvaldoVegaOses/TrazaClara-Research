"""Local documentary originals, deterministic extracts and project inboxes."""

import json
import re
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from research import Problem


MAX_FILE_BYTES = 25 * 1024 * 1024
MAX_TEXT_LENGTH = 2_000_000
MAX_LOCATIONS = 5000
MAX_EXTRACT_BYTES = 24 * 1024 * 1024
FORMATS = {"pdf", "docx", "txt"}
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def file_format(name):
    if (not isinstance(name, str) or not 0 < len(name) <= 255
            or name in {".", ".."} or any(ch in "/\\:" or ord(ch) < 32 for ch in name)):
        raise Problem("Nombre de archivo inválido.")
    suffix = Path(name).suffix.lower().removeprefix(".")
    if suffix not in FORMATS:
        raise Problem("Seleccione un archivo PDF, DOCX o TXT.", 415)
    return suffix


def location(kind, number, label, text):
    return dict(id=f"{kind}-{number}", label=label, text=text.strip())


def pdf_section_starts(reader, page_count):
    starts = {}
    for bookmark in reader.outline:
        if isinstance(bookmark, list):
            continue
        index = reader.get_destination_page_number(bookmark)
        title = " ".join(str(bookmark.title or "").split())[:140]
        if index is not None and 0 <= index < page_count and title:
            starts.setdefault(index + 1, title)
    return starts


def pdf_locations(raw):
    from pypdf import PdfReader, __version__
    from pypdf.errors import PyPdfError

    if not raw.startswith(b"%PDF-"):
        raise Problem("El archivo no contiene un PDF válido.")
    try:
        reader = PdfReader(BytesIO(raw))
        if reader.is_encrypted:
            return "pypdf " + __version__, {}, []
        page_count = len(reader.pages)
        if page_count > MAX_LOCATIONS:
            raise Problem("El PDF supera el límite de páginas de la biblioteca.", 413)
        metadata = reader.metadata
        try:
            sections = pdf_section_starts(reader, page_count)
        except (PyPdfError, AttributeError, IndexError, KeyError, TypeError, ValueError, RecursionError):
            # Page coordinates remain usable when the optional bookmark tree is invalid.
            sections = {}
        parts = []
        total = 0
        section = ""
        for number, page in enumerate(reader.pages, 1):
            stream = page.get_contents()
            if stream is not None and len(stream.get_data()) > 8 * 1024 * 1024:
                raise Problem("Una página supera el límite de extracción del PDF.", 413)
            section = sections.get(number, section)
            label = f"Página {number} · {section}" if section else f"Página {number}"
            part = location("page", number, label, page.extract_text() or "")
            total += len(part["text"])
            if total > MAX_TEXT_LENGTH:
                raise Problem("El documento supera el límite de texto extraído.", 413)
            parts.append(part)
    except (PyPdfError, KeyError, TypeError, ValueError, OSError, RecursionError):
        raise Problem("No se pudo leer la estructura del PDF.") from None
    return ("pypdf " + __version__,
            {"title": metadata.title, "author": metadata.author} if metadata else {}, parts)


def xml_part(archive, name):
    info = archive.getinfo(name)
    if info.file_size > 8 * 1024 * 1024:
        raise Problem("Una sección XML del DOCX supera el límite de extracción.", 413)
    raw = archive.read(info)
    text = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise Problem("El documento contiene una declaración XML no admitida.")
    return ElementTree.fromstring(text)


def docx_locations(raw):
    try:
        with ZipFile(BytesIO(raw)) as archive:
            body = xml_part(archive, "word/document.xml").find(f"{WORD}body")
            if body is None:
                raise Problem("El DOCX no contiene un cuerpo de documento.")
            metadata = {}
            if "docProps/core.xml" in archive.namelist():
                core = xml_part(archive, "docProps/core.xml")
                metadata = {"title": core.findtext("{*}title"), "author": core.findtext("{*}creator")}
    except (BadZipFile, KeyError, RuntimeError, UnicodeError, ElementTree.ParseError, NotImplementedError):
        raise Problem("No se pudo leer la estructura del DOCX.") from None
    parts = []
    chapter = ""
    inline = {f"{WORD}br": "\n", f"{WORD}tab": "\t"}
    for number, paragraph in enumerate(body.iter(f"{WORD}p"), 1):
        text = "".join((node.text or "") if node.tag == f"{WORD}t" else inline.get(node.tag, "")
                       for node in paragraph.iter()).strip()
        if not text:
            continue
        style = paragraph.find(f"{WORD}pPr/{WORD}pStyle")
        outline = paragraph.find(f"{WORD}pPr/{WORD}outlineLvl")
        if ((style is not None and re.match(r"^(heading|t[ií]tulo)\s*\d+$",
                                            style.get(f"{WORD}val", ""), re.IGNORECASE))
                or (outline is not None and outline.get(f"{WORD}val") in set("012345678"))):
            chapter = " ".join(text.split())[:140]
        label = f"{chapter} · párrafo {number}" if chapter else f"Párrafo {number}"
        parts.append(location("paragraph", number, label, text))
    return "docx-xml 1", metadata, parts


def txt_locations(raw):
    try:
        text = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
    except UnicodeError:
        raise Problem("El TXT debe usar UTF-8 o UTF-16 con BOM.") from None
    if re.search(r"[\x00-\x08\x0b\x0e-\x1f]", text):
        raise Problem("El TXT contiene caracteres de control binarios.")
    parts = []
    start = 1
    lines = []
    for number, line in enumerate([*text.splitlines(), ""], 1):
        if line.strip():
            if not lines:
                start = number
            lines.append(line)
        elif lines:
            label = f"Líneas {start}–{number - 1}" if number - start > 1 else f"Línea {start}"
            parts.append(location("line", start, label, "\n".join(lines)))
            lines.clear()
    return "txt 1", {}, parts


def extract(format_name, raw):
    parser = {"pdf": pdf_locations, "docx": docx_locations, "txt": txt_locations}[format_name]
    try:
        extractor, metadata, parts = parser(raw)
    except ModuleNotFoundError:
        raise Problem("Instale las dependencias de TrazaClara para importar PDF.", 503) from None
    if len(parts) > MAX_LOCATIONS or sum(len(part["text"]) for part in parts) > MAX_TEXT_LENGTH:
        raise Problem("El documento supera el límite de extracción de la biblioteca.", 413)
    return extractor, metadata, parts


class DocumentRepository:
    def __init__(self, data_dir):
        self.root = Path(data_dir).resolve() / "biblioteca"

    def child(self, *parts):
        path = self.root.joinpath(*parts)
        # Check against the configured data directory, even if biblioteca is a symlink.
        if not path.resolve().is_relative_to(self.root.parent):
            raise Problem("Ubicación documental inválida.", 409)
        return path

    def inbox_path(self, project, shared):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", project):
            raise Problem("Identificador de proyecto incompatible con la carpeta de entrada.", 409)
        path = self.child("00_entrada") if shared else self.child("00_entrada", project)
        if path.resolve() != path:
            raise Problem("La carpeta de entrada debe ser propia del proyecto.", 409)
        return path

    def prepare(self):
        path = self.child("00_entrada")
        if path.resolve() != path:
            raise Problem("La carpeta de entrada debe pertenecer al repositorio.", 409)
        path.mkdir(parents=True, exist_ok=True)

    def inbox(self, project, shared):
        path = self.inbox_path(project, shared)
        try:
            path.mkdir(parents=True, exist_ok=True)
            files = sorted(item.name for item in path.iterdir()
                           if item.is_file() and item.resolve() == item
                           and item.suffix.lower().removeprefix(".") in FORMATS)
        except OSError:
            raise Problem("No se pudo abrir la carpeta de entrada.", 503) from None
        return dict(directory=str(path), files=files)

    def read_inbox(self, project, shared, name):
        file_format(name)
        path = self.inbox_path(project, shared) / name
        if path.resolve() != path or not path.is_file():
            raise Problem("Archivo inexistente en la carpeta de entrada del proyecto.", 404)
        try:
            with path.open("rb") as stream:
                return stream.read(MAX_FILE_BYTES + 1)
        except OSError:
            raise Problem("No se pudo leer el archivo de entrada.", 503) from None

    def artifact(self, kind, digest):
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise Problem("Huella documental inválida.", 409)
        path = self.child(kind, "sha256", digest[:2], digest)
        if path.resolve() != path:
            raise Problem("Ubicación documental inválida.", 409)
        return path

    def read(self, kind, digest, limit):
        path = self.artifact(kind, digest)
        try:
            with path.open("rb") as stream:
                content = stream.read(limit + 1)
        except OSError:
            raise Problem("El archivo del repositorio documental no está disponible.", 409) from None
        if len(content) > limit or sha256(content).hexdigest() != digest:
            raise Problem("La huella del archivo documental no coincide.", 409)
        return content

    def store(self, kind, content, limit):
        digest = sha256(content).hexdigest()
        path = self.artifact(kind, digest)
        temporary = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                self.read(kind, digest, limit)
            else:
                with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
                    temporary = Path(stream.name)
                    stream.write(content)
                temporary.replace(path)
        except OSError:
            raise Problem("No se pudo preservar el archivo en el repositorio local.", 503) from None
        finally:
            if temporary:
                temporary.unlink(missing_ok=True)
        return digest

    def preserve(self, raw, locations):
        content = json.dumps(locations, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if len(content) > MAX_EXTRACT_BYTES:
            raise Problem("El índice de localizadores supera el límite de la biblioteca.", 413)
        return (self.store("originales", raw, MAX_FILE_BYTES),
                self.store("textos", content, MAX_EXTRACT_BYTES))

    def locations(self, digest):
        return json.loads(self.read("textos", digest, MAX_EXTRACT_BYTES))
