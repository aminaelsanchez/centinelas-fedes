"""Informe de solo lectura sobre el registro operativo de FEDES."""

import argparse
from collections import Counter
from datetime import date
import re
import sys
from urllib.parse import urlsplit


MASTER_ID = "1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss"
SCOPE = "https://www.googleapis.com/auth/spreadsheets.readonly"
SENTINELS = {
    "C01": "Cooperación internacional",
    "C02": "Filantropía institucional",
    "C03": "Investigación e innovación",
    "C04": "Coincidencias POST",
}
TABLES = {
    "Corridas": ("M", "ID de corrida"),
    "Council": ("Q", "Expediente"),
    "Criba Council": ("U", "Clave de criba"),
    "Oportunidades": ("W", "ID de fila"),
}
PASS = "Pasa a revisión humana"
CURRENT_KEY = re.compile(r"^(C0[1-4])-\d{4}-\d{2}-\d{2}_\d{4}_ECT$")


def cell(row, index):
    return row[index] if index < len(row) else ""


def https_url(value):
    if not isinstance(value, str) or any(char.isspace() for char in value):
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme == "https" and bool(parsed.hostname)
    except ValueError:
        return False


def valid_date(value):
    # Sheets normally returns a serial for unformatted native dates.
    if type(value) in (int, float):
        return 0 < value < 100000
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)) and bool(
            date.fromisoformat(value)
        )
    except (TypeError, ValueError):
        return False


def duplicate_keys(rows):
    counts = Counter(row[0] for row in rows if row and row[0])
    return sorted(key for key, count in counts.items() if count > 1)


def preparation_status(row, crib_rows):
    version = cell(row, 4)
    key = f"{row[0]}|{version}"
    matches = [entry for entry in crib_rows if entry and entry[0] == key]
    if not version or len(matches) != 1:
        return "requiere verificar la unicidad de la criba para la versión vigente"
    criba = matches[0]
    if (
        cell(criba, 1) != row[0]
        or cell(criba, 2) != version
        or cell(criba, 3) != cell(row, 2)
        or cell(criba, 5) != cell(row, 1)
        or cell(criba, 17) != cell(row, 9)
    ):
        return "requiere resolver diferencias entre Council y Criba Council"
    if cell(row, 9) != PASS:
        return f"fuera de preparación, {cell(row, 9) or 'sin dictamen'}"
    if (
        not https_url(cell(criba, 15))
        or not https_url(cell(criba, 16))
        or not str(cell(criba, 18)).strip()
        or not str(cell(criba, 20)).strip()
    ):
        return "requiere completar evidencia técnica"
    if not (
        cell(row, 10) == "Acreditada"
        and cell(row, 11) == "Autorizar preparación"
        and str(cell(row, 12)).strip()
        and valid_date(cell(row, 13))
        and https_url(cell(row, 14))
        and cell(row, 15) == version
        and cell(row, 16) == "Autorizada"
    ):
        return "requiere completar o validar la autorización humana"
    return "campos coherentes; todavía hay que verificar el acta y las bases vigentes"


def latest_runs(rows):
    latest = {}
    for row in rows:
        if not row:
            continue
        match = CURRENT_KEY.fullmatch(str(row[0]))
        if match and cell(row, 1) == SENTINELS[match[1]]:
            latest[match[1]] = max(latest.get(match[1], ""), row[0])
    return latest


def report(tables):
    findings = []
    for name, rows in tables.items():
        for key in duplicate_keys(rows):
            findings.append(f"{name}: clave duplicada {key}")
    latest = latest_runs(tables["Corridas"])
    print("Últimas corridas programadas")
    for code, label in SENTINELS.items():
        print(f"  {code} {label}: {latest.get(code, 'sin registro en el rango leído')}")
    reviewed_runs = set(latest.values())
    for row in tables["Oportunidades"]:
        if row and cell(row, 1) in reviewed_runs and not cell(row, 22):
            findings.append(f"Oportunidades: falta justificación W en {row[0]}")
    print("\nExpedientes en Council")
    duplicates = set(duplicate_keys(tables["Council"]))
    for row in tables["Council"]:
        if row and row[0]:
            status = "expediente duplicado" if row[0] in duplicates else preparation_status(
                row, tables["Criba Council"]
            )
            print(f"  {row[0]}: {status}")
    if findings:
        print("\nIncidencias")
        print("\n".join(f"  {finding}" for finding in findings))
    return bool(findings)


def read_tables(sheet_id, limit):
    import google.auth
    from google.auth.transport.requests import AuthorizedSession

    credentials, _ = google.auth.default(scopes=[SCOPE])
    ranges = [f"'{name}'!A1:{width}{limit + 1}" for name, (width, _) in TABLES.items()]
    with AuthorizedSession(credentials) as session:
        response = session.get(
            f"https://sheets.googleapis.com/v4/spreadsheets/{sheet_id}/values:batchGet",
            params={"ranges": ranges, "valueRenderOption": "UNFORMATTED_VALUE"},
            timeout=25,
        )
        response.raise_for_status()
        values = response.json().get("valueRanges", [])
    if len(values) != len(TABLES):
        raise ValueError("La respuesta no incluye las cuatro pestañas requeridas")
    result = {}
    for (name, (_, header)), block in zip(TABLES.items(), values, strict=True):
        cells = block.get("values", [])
        if not cells or cell(cells[0], 0) != header:
            raise ValueError(f"El encabezado de {name} no coincide con el registro FEDES")
        if len(cells) > limit:
            raise ValueError(f"El rango de {name} llega al límite, amplía --filas")
        result[name] = cells[1:]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hoja", default=MASTER_ID, help="ID de la hoja maestra o de prueba")
    parser.add_argument("--filas", default=250, type=int, help="límite de filas a examinar")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.hoja):
        parser.error("--hoja requiere el ID sin la URL")
    if not 2 <= args.filas <= 999:
        parser.error("--filas debe estar entre 2 y 999")
    try:
        return int(report(read_tables(args.hoja, args.filas)))
    except ImportError:
        print("Instala las dependencias de herramientas/requirements.txt.", file=sys.stderr)
    except Exception as exc:
        print(f"No se completó la lectura ({type(exc).__name__}).", file=sys.stderr)
        if isinstance(exc, ValueError):
            print(str(exc), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
