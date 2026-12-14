#!/usr/bin/env python3
import unittest

from diagnostics import classify_error, mask


class TestMask(unittest.TestCase):
    def test_replaces_complete_token_with_asterisks(self):
        token = "sample_tok_x9q2w"
        text = "header=sample_tok_x9q2w and more"
        self.assertEqual(mask(text, token), "header=*** and more")

    def test_empty_token_does_not_change_text(self):
        text = "keep this sample_tok_x9q2w intact"
        self.assertEqual(mask(text, ""), text)

    def test_non_str_text_is_converted_then_masked(self):
        self.assertEqual(mask(88007766, "0077"), "88***66")


class TestClassifyError(unittest.TestCase):
    def test_network_kind_is_communication(self):
        result = classify_error(0, {"kind": "network"})
        self.assertIn("通信", result)

    def test_http_401_or_auth_codes_are_authentication(self):
        self.assertIn("認証", classify_error(401, {"kind": "http"}))
        for code in (102, 190, 463, 467):
            self.assertIn("認証", classify_error(400, {"kind": "http", "code": code}))

    def test_http_403_or_permission_codes_are_authorization(self):
        self.assertIn("権限", classify_error(403, {"kind": "http"}))
        for code in (3, 10, 200, 250, 299):
            self.assertIn("権限", classify_error(400, {"kind": "http", "code": code}))

    def test_other_http_includes_status_number(self):
        result = classify_error(429, {"kind": "http", "code": 1})
        self.assertIn("429", result)


if __name__ == "__main__":
    unittest.main()

