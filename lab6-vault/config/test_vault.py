from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from .vault import read_secret_key


@patch.object(Path, "read_text", return_value="example-token\n")
class VaultTests(SimpleTestCase):
    @patch("config.vault.urlopen")
    def test_reads_kv_v2_with_token(self, open_url, token):
        open_url.return_value = BytesIO(b'{"data":{"data":{"django_secret_key":"test-key"}}}')
        self.assertEqual(read_secret_key("http://vault:8200/", "token"), "test-key")
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "http://vault:8200/v1/secret/data/planner")
        self.assertEqual(request.get_header("X-vault-token"), "example-token")

    @patch("config.vault.urlopen")
    def test_invalid_key_or_unavailable_service_stops_startup(self, open_url, token):
        open_url.side_effect = [
            BytesIO(b'{}'), BytesIO(b'{"data":{"data":{"django_secret_key":""}}}'),
            OSError("unavailable"),
        ]
        for _ in range(3):
            with self.assertRaises(ImproperlyConfigured):
                read_secret_key("http://vault:8200", "token")
