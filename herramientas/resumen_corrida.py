"""Envía por AgentMail el resumen ejecutivo de una corrida verificada."""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

import requests

from .auditar import MASTER_ID, SENTINELS, cell
from .verificar_agentmail import (
    TIMEOUT, VerificationError, _send_message, _verified_connection,
)


PROGRAMACION = Path(__file__).resolve().parents[1] / "automaciones" / "programacion.json"
CORRIDAS_URL = f"https://docs.google.com/spreadsheets/d/{MASTER_ID}/edit#gid=1171561468"
ENCABEZADOS = (
    "ID de corrida", "Centinela", "Fecha Ecuador", "Fecha UTC", "Tipo", "Estado",
    "Fuentes observadas", "Oportunidades", "Cambios", "Comparación", "Incidencias", "Alerta",
)
RUN_ID = re.compile(r"(C0[123])-\d{4}-\d{2}-\d{2}(?:_\d{4}_ECT|-[A-Z0-9-]+)")


def build_summary(run_id, rows, settings, now):
    code = RUN_ID.fullmatch(run_id)
    if not code or not rows or tuple(rows[0][:12]) != ENCABEZADOS:
        raise VerificationError("Corridas: el identificador o los encabezados no son válidos.")
    matches = [row for row in rows[1:] if cell(row, 0) == run_id]
    if len(matches) != 1:
        raise VerificationError("Corridas: se requiere una única fila para el ID solicitado.")
    row = matches[0]
    local_zone = ZoneInfo(settings["zona_horaria"])
    try:
        recorded = datetime.fromisoformat(str(cell(row, 3)).replace("Z", "+00:00"))
        if recorded.utcoffset() != timedelta(0):
            raise ValueError
    except ValueError:
        raise VerificationError("Corridas: la fila requiere una fecha UTC válida.") from None
    if now - recorded >= timedelta(hours=24) or recorded - now > timedelta(minutes=5):
        raise VerificationError("Corridas: la fecha queda fuera de la ventana de entrega de 24 horas.")
    day = recorded.astimezone(local_zone).date().isoformat()
    if row[1:3] != [SENTINELS[code[1]], day] or run_id[4:14] != day or not cell(row, 5):
        raise VerificationError("Corridas: el centinela, la fecha o el estado de la fila no coincide.")
    delivery_id = "fedes-resumen-" + hashlib.sha256(run_id.encode()).hexdigest()[:32]
    text = "\n".join((
        f"{row[1]} · {day} (Ecuador)",
        f"Corrida: {run_id} · {cell(row, 4)}",
        f"Estado: {cell(row, 5)}",
        f"Fuentes observadas: {cell(row, 6)} | Oportunidades: {cell(row, 7)} | Cambios: {cell(row, 8)}",
        f"Alertas: {cell(row, 11) or 'Sin registro'}",
        "",
        f"Hallazgos e incidencias: {cell(row, 10) or 'Sin incidencias registradas.'}",
        "",
        f"Registro oficial: {CORRIDAS_URL}",
    ))
    return delivery_id, {
        **settings["resumen"],
        "subject": f"Centinelas FEDES · Resumen de {run_id}",
        "text": text,
        "labels": [delivery_id],
    }


def send_summary(config, delivery_id, message):
    inbox_url, headers = _verified_connection(lambda: config, for_send=True)
    try:
        response = requests.get(
            f"{inbox_url}/messages",
            headers=headers,
            params={"labels": delivery_id, "limit": 1},
            timeout=TIMEOUT,
            allow_redirects=False,
        )
        if response.status_code != 200:
            raise VerificationError(f"AgentMail: la comprobación de duplicados devolvió HTTP {response.status_code}.")
        previous = response.json()["messages"]
        if not isinstance(previous, list):
            raise ValueError
    except (requests.RequestException, ValueError, KeyError, TypeError):
        raise VerificationError("AgentMail: no se pudo verificar si el resumen ya se envió.") from None
    if previous:
        if not any(delivery_id in entry.get("labels", []) for entry in previous if isinstance(entry, dict)):
            raise VerificationError("AgentMail: el filtro de duplicados devolvió un resultado inesperado.")
        return None
    return _send_message(inbox_url, {**headers, "Idempotency-Key": delivery_id}, message)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corrida", help="ID exacto de la fila verificada en Corridas")
    parser.add_argument("--vista-previa", action="store_true")
    args = parser.parse_args(argv)
    try:
        settings = json.loads(PROGRAMACION.read_text(encoding="utf-8"))
        # El ejecutor obtiene estos dos objetos del conector de Drive. No se
        # pasa la clave ni se persisten los datos de entrada en archivos.
        data = json.load(sys.stdin)
        delivery_id, message = build_summary(
            args.corrida, data["corridas"], settings, datetime.now(timezone.utc),
        )
        if args.vista_previa:
            print(message["text"])
        elif send_summary(data["configuracion"], delivery_id, message):
            print("AgentMail aceptó el resumen.")
        else:
            print("El resumen ya consta en AgentMail.")
    except (VerificationError, OSError, ValueError, KeyError, TypeError) as error:
        print(str(error) if isinstance(error, VerificationError) else "Entrada o programación inválida.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
