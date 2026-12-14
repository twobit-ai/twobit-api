import json
import unittest
from unittest.mock import patch
from twobit_api import TwoBit, TwoBitError


class ClientTest(unittest.TestCase):
    def setUp(self):
        self.client = TwoBit("dummy")
        factory = patch("twobit_api.HTTPSConnection")
        self.conn = factory.start().return_value
        self.addCleanup(factory.stop)
        self.response = self.conn.getresponse.return_value
        self.response.status = 200
        self.response.getheader.return_value = "application/json"
        self.response.read.return_value = b'{"data": {}}'

    def test_arguments(self):
        self.assertEqual(self.client.profile("a+b"), {"data": {}})
        self.assertEqual(self.conn.request.call_args.args[1], "/v1/people/profile?username=a%2Bb&fresh=false")
        self.client.search_people({"limit": 1})
        method, path, payload, headers = self.conn.request.call_args.args
        self.assertEqual((method, path), ("POST", "/v1/people/search"))
        self.assertEqual(json.loads(payload), {"limit": 1})
        self.assertEqual(headers["X-API-Key"], "dummy")

    def test_csv_and_errors(self):
        self.response.getheader.return_value = "text/csv"
        self.response.read.return_value = b"id,name"
        self.assertEqual(self.client.request("GET", "/v1/people/exports/1/file"), b"id,name")
        self.response.status = 429
        self.response.headers = {"Retry-After": "5"}
        with self.assertRaises(TwoBitError) as err:
            self.client.check_key()
        self.assertEqual((err.exception.status, err.exception.retry_after), (429, "5"))
        self.assertEqual(self.conn.request.call_count, 2)
        self.assertTrue(self.conn.close.called)

    def test_bad_arguments(self):
        with self.assertRaises(ValueError):
            self.client.request("GET", "https://example.org")
        with self.assertRaises(TypeError):
            self.client.profile("a", fresh="false")
        self.conn.request.assert_not_called()
