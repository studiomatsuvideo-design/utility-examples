#!/usr/bin/env python3
"""Offline tests for generic minify helpers. Fixtures are fictional."""
from __future__ import annotations

import re
import unittest

from html_minify import (
    MinifyError,
    collapse_html,
    minify_css,
    minify_js,
    strip_js_comments,
)


class TestStripJsComments(unittest.TestCase):
    def test_strips_line_and_block_comments(self):
        src = "var a=1; // keep-out\n/* block */var b=2;"
        out = strip_js_comments(src)
        self.assertNotIn("keep-out", out)
        self.assertNotIn("block", out)
        self.assertIn("var a=1;", out)
        self.assertIn("var b=2;", out)

    def test_keeps_slashes_inside_strings(self):
        src = 'var s="http://example.test/x"; // trail'
        out = strip_js_comments(src)
        self.assertIn("http://example.test/x", out)
        self.assertNotIn("trail", out)

    def test_keeps_regex_literal(self):
        src = "var r=/https:\\/\\/x\\.test\\/a+/g; // drop"
        out = strip_js_comments(src)
        self.assertIn("/https:\\/\\/x\\.test\\/a+/g", out)
        self.assertNotIn("drop", out)

    def test_regex_after_return(self):
        src = "return /foo/;"
        self.assertEqual(strip_js_comments(src).strip(), "return /foo/;")

    def test_division_is_not_treated_as_regex(self):
        src = "var x=a/b/c;"
        self.assertEqual(strip_js_comments(src), src)

    def test_template_literal_is_rejected(self):
        with self.assertRaises(MinifyError):
            strip_js_comments("var s=`x`;")

    def test_unclosed_block_comment_is_rejected(self):
        with self.assertRaises(MinifyError):
            strip_js_comments("var a=1; /* oops")


class TestMinifyJs(unittest.TestCase):
    def test_joins_statements_on_one_line(self):
        src = "var a=1;\n// note\nvar b=2;"
        self.assertEqual(minify_js(src), "var a=1;var b=2;")

    def test_inserts_space_between_identifiers(self):
        src = "return\nfoo"
        with self.assertRaises(MinifyError):
            minify_js(src)

    def test_inserts_space_between_words_on_separate_safe_lines(self):
        src = "var foo\n= 1;"
        self.assertEqual(minify_js(src), "var foo= 1;")


class TestMinifyCss(unittest.TestCase):
    def test_removes_comments_and_newlines(self):
        src = "body {\n  color: red; /* accent */\n}\n"
        out = minify_css(src)
        self.assertEqual(out, "body{color: red;}")
        self.assertNotIn("\n", out)
        self.assertNotIn("accent", out)

    def test_preserves_comment_like_text_in_strings(self):
        src = 'div{content:"/* keep */";}'
        self.assertEqual(minify_css(src), 'div{content:"/* keep */";}')

    def test_unclosed_string_is_rejected(self):
        with self.assertRaises(MinifyError):
            minify_css('div{content:"oops;}')


class TestCollapseHtml(unittest.TestCase):
    def test_drops_comments_and_newlines_outside_protected_tags(self):
        src = "<div>\n  <!-- note -->\n  <p>Hi</p>\n</div>"
        self.assertEqual(collapse_html(src), "<div> <p>Hi</p> </div>")

    def test_preserves_pre_inner_text(self):
        src = "<div>\n<pre>a\nb\nc</pre>\n</div>"
        out = collapse_html(src)
        self.assertIn("<pre>a\nb\nc</pre>", out)
        outside = re.sub(r"<pre\b[^>]*>.*?</pre>", "", out, flags=re.S)
        self.assertNotIn("\n", outside)

    def test_preserves_script_and_style_inner_text(self):
        src = "<div>\n<style>\n.x{a:1}\n</style>\n<script>\nvar n=1;\n</script>\n</div>"
        out = collapse_html(src)
        self.assertIn("<style>\n.x{a:1}\n</style>", out)
        self.assertIn("<script>\nvar n=1;\n</script>", out)


if __name__ == "__main__":
    unittest.main()
