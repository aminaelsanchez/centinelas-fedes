from datetime import datetime, timezone
import json
import unittest
from unittest.mock import Mock, patch

from herramientas import resumen_corrida as resumen


class ResumenCorridaTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 10, 14, 30, tzinfo=timezone.utc)
        self.run_id = "C01-2026-12-10_0900_ECT"
        self.row = [
            self.run_id, "Cooperación internacional", "2026-12-10",
            "2026-12-10T14:20:00Z", "programada", "completa", 8, 0, 0, "",
            "Sin cambios materiales.", "Sin alertas",
        ]
        self.settings = json.loads(resumen.PROGRAMACION.read_text(encoding="utf-8"))
        self.rows = [list(resumen.ENCABEZADOS), self.row]

    def test_summary_includes_authorized_recipients_and_zero_counts(self):
        label, message = resumen.build_summary(self.run_id, self.rows, self.settings, self.now)
        self.assertEqual(message["labels"], [label])
        self.assertEqual(message["to"], ["anabelregaladoc@gmail.com"])
        self.assertEqual(message["cc"], ["aminael.iv@gmail.com"])
        self.assertIn("Oportunidades: 0 | Cambios: 0", message["text"])
        self.assertIn(resumen.CORRIDAS_URL, message["text"])

    def test_duplicate_rows_and_old_runs_do_not_produce_mail(self):
        with self.assertRaisesRegex(resumen.VerificationError, "única fila"):
            resumen.build_summary(self.run_id, self.rows + [self.row], self.settings, self.now)
        with self.assertRaisesRegex(resumen.VerificationError, "24 horas"):
            resumen.build_summary(
                self.run_id, self.rows, self.settings, self.now.replace(day=12),
            )

    def test_delivery_uses_same_label_and_idempotency_key_and_skips_sent_mail(self):
        label, message = resumen.build_summary(self.run_id, self.rows, self.settings, self.now)
        url = "https://api.agentmail.to/v0/inboxes/inbox"
        headers = {"Authorization": "Bearer clave-de-prueba"}
        first = Mock(status_code=200, **{"json.return_value": {"messages": []}})
        second = Mock(status_code=200, **{"json.return_value": {"messages": [{"labels": [label]}]}})
        with (
            patch.object(resumen, "_verified_connection", return_value=(url, headers)),
            patch.object(resumen.requests, "get", side_effect=[first, second]) as get,
            patch.object(resumen, "_send_message", return_value="message-id") as send,
        ):
            self.assertEqual(resumen.send_summary({}, label, message), "message-id")
            self.assertIsNone(resumen.send_summary({}, label, message))
        send.assert_called_once_with(url, {**headers, "Idempotency-Key": label}, message)
        self.assertEqual(get.call_args.kwargs["params"], {"labels": label, "limit": 1})
