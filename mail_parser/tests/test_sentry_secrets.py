from unittest import mock

import sentry_sdk
from django.conf import settings
from django.test import SimpleTestCase
from sentry_sdk.transport import Transport

from mail_parser.tasks.mail_retriever import MailRetriever

PASSWORD = "FAKE-IMAP-PASSWORD"


class SentrySecretsTest(SimpleTestCase):
    def _payload_of_failed_mail_connection(self, **options):
        """Return what the SDK would send when the mail server is unreachable"""
        payloads = []

        class CapturingTransport(Transport):
            def capture_envelope(self, envelope):
                payloads.append(envelope.serialize().decode())

        client = sentry_sdk.Client(
            dsn="http://key@127.0.0.1:9/1", transport=CapturingTransport, **options
        )
        with (
            sentry_sdk.new_scope() as scope,
            mock.patch("imaplib.IMAP4_SSL", side_effect=ConnectionRefusedError),
        ):
            scope.set_client(client)
            try:
                MailRetriever("localhost", 993, "user", PASSWORD, [])
            except ConnectionRefusedError as e:
                scope.capture_exception(e)

        self.assertEqual(len(payloads), 1)
        self.assertIn("ConnectionRefusedError", payloads[0])
        return payloads[0]

    def test_mail_password_is_not_sent(self):
        payload = self._payload_of_failed_mail_connection(**settings.SENTRY_OPTIONS)
        self.assertNotIn(PASSWORD, payload)

    def test_sdk_sends_local_variables_by_default(self):
        """Guard: proves the test above would detect a leak"""
        self.assertIn(PASSWORD, self._payload_of_failed_mail_connection())
