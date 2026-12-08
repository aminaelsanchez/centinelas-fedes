from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
import unittest
from unittest.mock import Mock, patch

import requests

from herramientas import verificar_agentmail as agentmail


class AgentMailTest(unittest.TestCase):
    def setUp(self):
        self.test_key = "clave-ficticia-para-pruebas"
        environment = patch.dict(os.environ, {agentmail.KEY_VARIABLE: self.test_key})
        environment.start()
        self.addCleanup(environment.stop)
        self.config = {
            "inbox": agentmail.INBOX,
            "api_base": agentmail.API_BASE,
            "read_enabled": True,
            "send_enabled": False,
        }

    def test_get_verifies_exact_inbox_and_reloads_configuration(self):
        load = Mock(side_effect=[self.config, {**self.config, "api_key": "clave-antigua-en-drive"}])
        response = Mock(status_code=200)
        response.json.return_value = {"inbox_id": agentmail.INBOX}
        with patch.object(agentmail.requests, "get", return_value=response) as get:
            agentmail.verify_inbox(load)
            with patch.dict(os.environ, {agentmail.KEY_VARIABLE: "segunda-clave"}):
                agentmail.verify_inbox(load)
        self.assertEqual(load.call_count, 2)
        self.assertEqual(get.call_count, 2)
        first, second = get.call_args_list
        self.assertEqual(
            first.args,
            ("https://api.agentmail.to/v0/inboxes/centinelas-fedes%40agentmail.to",),
        )
        self.assertEqual(
            first.kwargs["headers"], {"Authorization": f"Bearer {self.test_key}"}
        )
        self.assertFalse(first.kwargs["allow_redirects"])
        self.assertEqual(second.kwargs["headers"], {"Authorization": "Bearer segunda-clave"})

    def test_invalid_configuration_never_contacts_agentmail(self):
        for invalid in (
            {"inbox": "otro@agentmail.to"},
            {"api_base": "https://otro.example/v0"},
            {"read_enabled": False, "send_enabled": True},
            {"read_enabled": "true"},
            {"send_enabled": 1},
        ):
            with (
                self.subTest(fields=tuple(invalid)),
                patch.object(agentmail.requests, "get") as get,
            ):
                with self.assertRaisesRegex(agentmail.VerificationError, "Configuración:"):
                    agentmail.verify_inbox(lambda: {**self.config, **invalid})
                get.assert_not_called()

    def test_missing_or_invalid_environment_secret_blocks_requests(self):
        for key in ("", "token\r\nOtro: valor"):
            with patch.dict(os.environ, {agentmail.KEY_VARIABLE: key}):
                with patch.object(agentmail.requests, "get") as get:
                    with self.assertRaisesRegex(agentmail.VerificationError, agentmail.KEY_VARIABLE):
                        agentmail.verify_inbox(lambda: self.config)
                    get.assert_not_called()

    def test_unexpected_identity_is_rejected(self):
        response = Mock(status_code=200)
        response.json.return_value = {"inbox_id": "otro@agentmail.to"}
        with patch.object(agentmail.requests, "get", return_value=response):
            with self.assertRaisesRegex(agentmail.VerificationError, "identidad"):
                agentmail.verify_inbox(lambda: self.config)

    def test_redirect_and_http_failures_do_not_display_response(self):
        for status in (302, 401, 403, 429, 500):
            response = Mock(status_code=status)
            with (
                self.subTest(status=status),
                patch.object(agentmail.requests, "get", return_value=response) as get,
            ):
                with self.assertRaisesRegex(agentmail.VerificationError, f"AgentMail:.*HTTP {status}"):
                    agentmail.verify_inbox(lambda: self.config)
                get.assert_called_once()
                response.json.assert_not_called()

    def test_connectivity_errors_do_not_echo_exception_details(self):
        original = requests.ConnectionError(self.test_key)
        output = StringIO()
        verify = agentmail.verify_inbox
        with (
            patch.object(agentmail.requests, "get", side_effect=original),
            patch.object(agentmail, "verify_inbox", side_effect=lambda: verify(lambda: self.config)),
            redirect_stdout(output),
            redirect_stderr(output),
        ):
            self.assertEqual(agentmail.main([]), 2)
        self.assertIn("Conectividad con AgentMail", output.getvalue())
        self.assertNotIn(self.test_key, output.getvalue())

    def test_drive_reads_only_the_expected_file(self):
        session = Mock()
        session.get.return_value = Mock(status_code=200, **{"json.return_value": self.config})
        with patch.object(agentmail.google.auth, "default", return_value=(Mock(), None)) as auth:
            with patch.object(agentmail, "AuthorizedSession") as authorized_session:
                authorized_session.return_value.__enter__.return_value = session
                self.assertEqual(agentmail.read_drive_configuration(), self.config)
        auth.assert_called_once_with(scopes=["https://www.googleapis.com/auth/drive.readonly"])
        session.get.assert_called_once_with(
            "https://www.googleapis.com/drive/v3/files/1mOTDMTmrqLXouI7VRNmFFkVlN5cmrU2T",
            params={"alt": "media"},
            timeout=agentmail.TIMEOUT,
            allow_redirects=False,
        )

    def test_drive_permission_denial_has_safe_message(self):
        with patch.object(agentmail.google.auth, "default", return_value=(Mock(), None)):
            with patch.object(agentmail, "AuthorizedSession") as authorized_session:
                session = authorized_session.return_value.__enter__.return_value
                session.get.return_value.status_code = 403
                with self.assertRaisesRegex(agentmail.VerificationError, "Drive:.*HTTP 403"):
                    agentmail.read_drive_configuration()
                session.get.return_value.json.assert_not_called()

    def test_send_requires_the_exact_authorized_recipient_and_enabled_flag(self):
        recipient = "destinatario@example.com"
        with patch.object(agentmail.requests, "get") as get, patch.object(agentmail.requests, "post") as post:
            load = Mock(return_value=self.config)
            with self.assertRaisesRegex(agentmail.VerificationError, "Autorización"):
                agentmail.send_test_email(recipient, "otro@example.com", load)
            load.assert_not_called()
            with self.assertRaisesRegex(agentmail.VerificationError, "send_enabled=false"):
                agentmail.send_test_email(recipient, recipient, load)
            get.assert_not_called()
            post.assert_not_called()

    def test_send_posts_once_after_get_and_does_not_retry_a_timeout(self):
        recipient = "destinatario@example.com"
        load = Mock(return_value={**self.config, "send_enabled": True})
        transport = Mock()
        transport.get.return_value = Mock(status_code=200, **{"json.return_value": {"inbox_id": agentmail.INBOX}})
        transport.post.return_value = Mock(status_code=200, **{"json.return_value": {"message_id": "prueba"}})
        with (
            patch.object(agentmail.requests, "get", transport.get),
            patch.object(agentmail.requests, "post", transport.post),
        ):
            agentmail.send_test_email(recipient, recipient, load)
            self.assertEqual([call[0] for call in transport.method_calls], ["get", "post"])
            self.assertEqual(transport.post.call_args.kwargs["json"]["to"], [recipient])
            self.assertEqual(transport.post.call_args.args[0], transport.get.call_args.args[0] + "/messages/send")
            self.assertFalse(transport.post.call_args.kwargs["allow_redirects"])
            transport.post.reset_mock(side_effect=True)
            transport.post.side_effect = requests.Timeout(self.test_key)
            with self.assertRaisesRegex(agentmail.VerificationError, "resultado del envío incierto") as error:
                agentmail.send_test_email(recipient, recipient, load)
            self.assertNotIn(self.test_key, str(error.exception))
            transport.post.assert_called_once()
