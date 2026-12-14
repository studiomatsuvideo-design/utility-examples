#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path

JS_PATH = Path(__file__).resolve().parent / "layout_check.js"
JS = JS_PATH.read_text(encoding="utf-8")

PASS_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
html, body { margin: 0; width: 1280px; height: 769px; overflow: hidden; }
#artboard { position: relative; width: 1280px; height: 769px; overflow: hidden; }
.box { width: 120px; height: 40px; overflow: hidden; }
</style></head>
<body>
<div id="artboard"><div class="box">ok</div></div>
</body></html>
"""

OUTSIDE_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
html, body { margin: 0; width: 1280px; height: 769px; overflow: hidden; }
#artboard { position: relative; width: 1280px; height: 769px; overflow: hidden; }
.out { position: absolute; left: 1200px; width: 200px; height: 20px; }
</style></head>
<body>
<div id="artboard"><div class="out">x</div></div>
</body></html>
"""

CLIP_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
html, body { margin: 0; width: 1280px; height: 769px; overflow: hidden; }
#artboard { position: relative; width: 1280px; height: 769px; overflow: hidden; }
.box { width: 80px; height: 20px; overflow: hidden; }
.wide { width: 200px; height: 20px; }
</style></head>
<body>
<div id="artboard"><div class="box" data-allow-clip><div class="wide">x</div></div></div>
</body></html>
"""

SIZE_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
html, body { margin: 0; overflow: hidden; }
#artboard { position: relative; width: 100px; height: 50px; overflow: hidden; }
</style></head>
<body>
<div id="artboard"></div>
</body></html>
"""


def playwright_available():
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        return False
    return True


def run_check(html, options=None):
    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory(prefix="layout_check_") as tmp:
        path = Path(tmp) / "fixture.html"
        path.write_text(html, encoding="utf-8")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                ctx = browser.new_context(viewport={"width": 1280, "height": 769})
                page = ctx.new_page()
                page.route(
                    "**/*",
                    lambda route: route.abort()
                    if not route.request.url.startswith("file:")
                    else route.continue_(),
                )
                page.goto(path.as_uri())
                return page.evaluate(
                    """([src, opts]) => {
                      const script = document.createElement("script");
                      script.textContent = src;
                      document.documentElement.appendChild(script);
                      return checkArtboardLayout(opts || undefined);
                    }""",
                    [JS, options],
                )
            finally:
                browser.close()


class TestLayoutCheckSource(unittest.TestCase):
    def test_named_function_exists(self):
        self.assertIn("function checkArtboardLayout(options)", JS)

    def test_labels_do_not_use_text_content(self):
        self.assertNotIn("textContent", JS)

    def test_no_unique_slide_names(self):
        self.assertNotRegex(JS, r"gig0[12]_")


@unittest.skipUnless(playwright_available(), "Playwright is not installed")
class TestLayoutCheckRuntime(unittest.TestCase):
    def test_pass_fixture_has_no_issues(self):
        self.assertEqual(run_check(PASS_HTML), [])

    def test_element_outside_artboard_is_reported(self):
        issues = run_check(OUTSIDE_HTML)
        self.assertTrue(any("outside artboard" in item for item in issues))
        self.assertTrue(all("textContent" not in item for item in issues))

    def test_allow_clip_is_skipped(self):
        self.assertEqual(run_check(CLIP_HTML), [])

    def test_size_mismatch_is_reported(self):
        issues = run_check(SIZE_HTML)
        self.assertTrue(any(item.startswith("artboard size") for item in issues))

    def test_missing_artboard(self):
        html = "<!DOCTYPE html><html><body></body></html>"
        self.assertEqual(run_check(html), ["artboard not found"])


if __name__ == "__main__":
    unittest.main()
