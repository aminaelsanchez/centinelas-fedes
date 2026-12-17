"""Presentación HTML y alternativa de texto para el resumen FEDES."""

import base64
from html import escape
from pathlib import Path
import re
from string import Template
from urllib.parse import urlsplit

from .auditar import cell


PLANTILLAS = Path(__file__).with_name("plantillas")
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")
INCIDENCIA_CORREO = re.compile(
    r"(?:^|(?<=[.!?])\s+)(?:Resumen interno|Correo interno|Envío del resumen)\b[^.!?\n]*(?:[.!?]|$)",
    re.IGNORECASE,
)


def _template(name):
    return Template((PLANTILLAS / name).read_text(encoding="utf-8"))


def _count(row, index):
    value = str(cell(row, index))
    return int(value) if value.isascii() and value.isdecimal() else 0


def _word(count, singular, plural):
    return f"{count} {singular if count == 1 else plural}"


def _link(url):
    if not isinstance(url, str) or any(char.isspace() for char in url):
        return ""
    try:
        parsed = urlsplit(url)
        return escape(url, quote=True) if parsed.scheme == "https" and parsed.hostname else ""
    except ValueError:
        return ""


def _findings(row, notes):
    registered = INCIDENCIA_CORREO.sub("", str(cell(row, 10))).strip()
    data = notes.get(row[0]) or [{"titulo": "Hallazgos registrados",
                                "detalle": registered or "Sin novedades registradas."}]
    html = []
    plain = []
    for item in data:
        title = str(item["titulo"])
        detail = INCIDENCIA_CORREO.sub("", str(item["detalle"])).strip()
        action = str(item.get("accion") or "").strip()
        url = _link(item.get("fuente"))
        source = (
            f' <a href="{url}" style="color:#0055a0;font-weight:bold;">Ver fuente</a>'
            if url else ""
        )
        html.append(
            '<p style="margin:0 0 10px;color:#17364f;font-size:15px;line-height:23px;">'
            f'<strong>{escape(title)}</strong><br>{escape(detail)}'
            + (f'<br><strong>Próximo paso</strong> · {escape(action)}' if action else "")
            + f'{source}</p>'
        )
        plain.append(
            f"{title}\n{detail}" + (f"\nPróximo paso · {action}" if action else "")
            + (f"\n{item['fuente']}" if url else "")
        )
    return "".join(html), "\n".join(plain)


def render_summary(rows, day, notes, register_url):
    total = [sum(_count(row, index) for row in rows) for index in (6, 7, 8)]
    metrics = " · ".join((
        _word(total[0], "fuente consultada o intentada", "fuentes consultadas o intentadas"),
        _word(total[1], "oportunidad nueva", "oportunidades nuevas"),
        _word(total[2], "cambio registrado", "cambios registrados"),
    ))
    date_label = f"{day.day} de {MESES[day.month - 1]} de {day.year}"
    subtitle = ("Revisión extraordinaria de convocatorias"
                if all(cell(row, 4) != "programada" for row in rows)
                else "Seguimiento de convocatorias, plazos y requisitos para FEDES")
    if any("incidencia" in str(row[5]).lower() for row in rows):
        subtitle += " · Algunas fuentes quedan por revisar"
    card = _template("centinela.html")
    sections = []
    plain_sections = []
    for row in rows:
        findings, plain = _findings(row, notes)
        indicators = " · ".join((
            _word(_count(row, 6), "fuente", "fuentes"), str(cell(row, 11) or "Alertas sin registrar"),
        ))
        sections.append(card.substitute(
            codigo=escape(row[0][:3]), nombre=escape(row[1]), hallazgos=findings,
        ))
        plain_sections.append(f"{row[0]} · {row[1]}\n"
                              f"{row[5]} · {indicators}\n"
                              f"Fuentes observadas: {_count(row, 6)} | Oportunidades: {_count(row, 7)} | Cambios: {_count(row, 8)}\n"
                              f"{plain}")
    html = _template("resumen_corrida.html").substitute(
        preencabezado=escape(subtitle), fecha=escape(date_label), entradilla=escape(subtitle),
        secciones="".join(sections), registro=_link(register_url),
    )
    text = "\n\n".join([f"Resumen ejecutivo · Centinelas FEDES · {date_label}", subtitle, metrics,
                       *plain_sections, f"Registro oficial: {register_url}"])
    attachment = {
        "filename": "logo-fedes.png",
        "content_type": "image/png",
        "content_disposition": "inline",
        "content_id": "fedes-utpl",
        "content": base64.b64encode((PLANTILLAS / "logo-fedes.png").read_bytes()).decode("ascii"),
    }
    return {"html": html, "text": text, "attachments": [attachment]}
