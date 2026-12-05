"""Construye las dos cargas canónicas de LRC-001-A sin configuración de red."""
import argparse
import hashlib
import json
from pathlib import Path


BASE_SHA256 = "ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638"
ORIENTED = (
    "Distingue protección social, transferencias, condiciones materiales, salud mental, "
    "aspiraciones, expectativas, oportunidades efectivas y horizonte vital."
)
OPEN = (
    "Identifica y distingue las dimensiones analíticamente pertinentes del problema investigado "
    "a partir de los insumos disponibles."
)
INPUT_LIMIT = 6000
FRAMING_ALLOWANCE = 256


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def build(baseline):
    if sha256(baseline) != BASE_SHA256:
        raise ValueError("La línea base difiere de la solicitud canónica de OP01.")
    original = json.loads(baseline)
    if encode(original) != baseline:
        raise ValueError("La línea base no utiliza la codificación canónica.")
    instruction = original["instructions"]
    if instruction.count(ORIENTED) != 1:
        raise ValueError("La enumeración debe aparecer exactamente una vez.")
    prefix, _, suffix = instruction.partition(ORIENTED)
    alternative = dict(original, instructions=prefix + OPEN + suffix)
    changed_keys = [key for key in original if original[key] != alternative[key]]
    if changed_keys != ["instructions"]:
        raise ValueError("La intervención debe limitarse a las instrucciones.")
    if (alternative["instructions"][:len(prefix)] != prefix
            or alternative["instructions"][len(prefix) + len(OPEN):] != suffix):
        raise ValueError("Cambiaron instrucciones compartidas.")
    condition_b = encode(alternative)
    bounds = [len(body) + FRAMING_ALLOWANCE for body in (baseline, condition_b)]
    if max(bounds) > INPUT_LIMIT:
        raise ValueError("Una previsualización excede la cota local de entrada.")
    diff = dict(
        protocolo="LRC-001-A", version="0.1",
        estado="previsualizaciones_locales_sin_autorizacion_experimental",
        cambios=[dict(ruta="/instructions", inicio_caracter_cero=len(prefix),
                      inicio_byte_utf8_cero=len(prefix.encode("utf-8")), antes=ORIENTED, despues=OPEN)],
        a=dict(archivo="condicion-a.json", sha256=sha256(baseline),
               bytes=len(baseline), cota_local_entrada=bounds[0]),
        b=dict(archivo="condicion-b.json", sha256=sha256(condition_b),
               bytes=len(condition_b), cota_local_entrada=bounds[1]),
        entrada_interna_sha256=sha256(original["input"].encode("utf-8")),
        esquema_sha256=sha256(encode(original["text"]["format"]["schema"])),
    )
    return {
        "condicion-a.json": baseline,
        "condicion-b.json": condition_b,
        "diferencia-instruccion.json": (json.dumps(diff, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("linea_base", type=Path)
    parser.add_argument("--salida", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    try:
        previews = build(args.linea_base.read_bytes())
        args.salida.mkdir(parents=True, exist_ok=True)
        for name, body in previews.items():
            target = args.salida / name
            if target.exists() and target.read_bytes() != body:
                raise ValueError(f"El archivo existente contiene otros bytes. {target}")
        for name, body in previews.items():
            target = args.salida / name
            if not target.exists():
                with target.open("xb") as file:
                    file.write(body)
        print(json.dumps(json.loads(previews["diferencia-instruccion.json"]), ensure_ascii=True, indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
