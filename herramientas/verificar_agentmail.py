"""Verifica el buzón de AgentMail con la configuración vigente en Drive."""

import argparse
from dataclasses import dataclass
import os
import re
import sys
from urllib.parse import quote

import google.auth
from google.auth.exceptions import GoogleAuthError, TransportError
from google.auth.transport.requests import AuthorizedSession
import requests


DRIVE_FILE_ID = "1mOTDMTmrqLXouI7VRNmFFkVlN5cmrU2T"
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive.readonly"
INBOX = "centinelas-fedes@agentmail.to"
API_BASE = "https://api.agentmail.to/v0"
KEY_VARIABLE = "AGENTMAIL_API_KEY"
TIMEOUT = 15


class VerificationError(Exception):
    """Error con un mensaje apto para mostrar al operador."""


@dataclass(frozen=True)
class Configuration:
    inbox: str
    api_base: str
    read_enabled: bool
    send_enabled: bool


def configuration_from(payload):
    if not isinstance(payload, dict):
        raise VerificationError("Configuración: se esperaba un objeto JSON.")
    inbox = payload.get("inbox")
    api_base = payload.get("api_base")
    if inbox != INBOX or api_base != API_BASE:
        raise VerificationError("Configuración: el buzón o la base de API no coincide.")
    read_enabled = payload.get("read_enabled")
    send_enabled = payload.get("send_enabled")
    if type(read_enabled) is not bool or type(send_enabled) is not bool:
        raise VerificationError("Configuración: los indicadores deben ser booleanos JSON.")
    return Configuration(inbox, api_base, read_enabled, send_enabled)


def read_drive_configuration():
    try:
        credentials, _ = google.auth.default(scopes=[DRIVE_SCOPE])
        with AuthorizedSession(credentials) as session:
            response = session.get(
                f"https://www.googleapis.com/drive/v3/files/{DRIVE_FILE_ID}",
                params={"alt": "media"},
                timeout=TIMEOUT,
                allow_redirects=False,
            )
    except (TransportError, requests.RequestException):
        raise VerificationError("Conectividad con Google Drive: falló la solicitud HTTPS.") from None
    except GoogleAuthError:
        raise VerificationError("Drive: no se pudo obtener autenticación de Google.") from None
    if response.status_code != 200:
        raise VerificationError(f"Drive: la lectura devolvió HTTP {response.status_code}.")
    try:
        return response.json()
    except ValueError:
        raise VerificationError("Configuración: el contenido de Drive no es JSON válido.") from None


def _verified_connection(read_configuration, *, for_send=False):
    config = configuration_from(read_configuration())
    if not config.read_enabled:
        raise VerificationError("Configuración: read_enabled=false. Verificación deshabilitada.")
    if for_send and not config.send_enabled:
        raise VerificationError("Configuración: send_enabled=false. Envío deshabilitado.")
    api_key = os.environ.get(KEY_VARIABLE, "")
    if not api_key or any(not 33 <= ord(character) <= 126 for character in api_key):
        raise VerificationError(f"Configuración: falta una clave válida en {KEY_VARIABLE}.")
    url = f"{config.api_base}/inboxes/{quote(config.inbox, safe='')}"
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=TIMEOUT,
            allow_redirects=False,
        )
    except requests.RequestException:
        raise VerificationError("Conectividad con AgentMail: falló la solicitud HTTPS.") from None
    if response.status_code != 200:
        raise VerificationError(f"AgentMail: el GET del buzón devolvió HTTP {response.status_code}.")
    try:
        inbox = response.json()
    except ValueError:
        raise VerificationError("AgentMail: el GET del buzón devolvió JSON inválido.") from None
    if not isinstance(inbox, dict) or inbox.get("inbox_id") != config.inbox:
        raise VerificationError("AgentMail: la identidad devuelta no coincide con el buzón esperado.")
    return url, headers


def verify_inbox(read_configuration=read_drive_configuration):
    _verified_connection(read_configuration)


def send_test_email(recipient, authorized_recipient, read_configuration=read_drive_configuration):
    if recipient != authorized_recipient or not re.fullmatch(r"[^\s@,;<>]+@[^\s@,;<>]+", recipient):
        raise VerificationError("Autorización: confirma la dirección exacta para este envío de prueba.")
    url, headers = _verified_connection(read_configuration, for_send=True)
    _send_message(
        url,
        headers,
        {
            "to": [recipient],
            "subject": "Prueba de AgentMail · Centinelas FEDES",
            "text": "Este es el correo de prueba solicitado para verificar AgentMail en Centinelas FEDES.",
        },
    )


def _send_message(url, headers, message):
    try:
        response = requests.post(
            f"{url}/messages/send",
            headers=headers,
            json=message,
            timeout=TIMEOUT,
            allow_redirects=False,
        )
    except requests.RequestException:
        raise VerificationError(
            "Conectividad con AgentMail: resultado del envío incierto. Revisa su estado antes de otro envío."
        ) from None
    if not 200 <= response.status_code < 300:
        raise VerificationError(f"AgentMail: el envío devolvió HTTP {response.status_code}. Revisa su estado.")
    try:
        receipt = response.json()
    except ValueError:
        receipt = None
    if not isinstance(receipt, dict) or not receipt.get("message_id"):
        raise VerificationError("AgentMail: respuesta sin comprobante. Revisa el estado del envío.")
    return receipt["message_id"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enviar-prueba-a", metavar="CORREO", help="envío de prueba excepcional")
    parser.add_argument("--destinatario-autorizado", metavar="CORREO", help="dirección aprobada para este envío")
    args = parser.parse_args(argv)
    try:
        if args.enviar_prueba_a is not None:
            send_test_email(args.enviar_prueba_a, args.destinatario_autorizado)
            print(f"AgentMail: aceptó el correo de prueba para {args.enviar_prueba_a}.")
        elif args.destinatario_autorizado is not None:
            parser.error("--destinatario-autorizado se usa con --enviar-prueba-a")
        else:
            verify_inbox()
            print(f"AgentMail: buzón {INBOX} verificado mediante GET.")
    except VerificationError as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
