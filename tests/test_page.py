"""Browser checks of the review page. The browser must be the Zenbook's, never this PC's:

  MODS_TEST_PORT=8931 python3 -B tests/fixture.py /tmp/mods-fixture-dir &     # server in a throwaway clone
  MODS_TEST_PORT=8931 MODS_FIXTURE_FILE=/tmp/mods-fixture-dir vx-zenbook-browser run --serve 8931 -- \\
      uv run --with playwright python -B -W ignore -m unittest tests.test_page -v
"""
import json, os, sys, time, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_review import Env, git  # noqa: E402

CDP = os.environ.get("VX_BROWSER_CDP_URL")


@unittest.skipUnless(CDP and os.environ.get("MODS_TEST_PORT") and os.environ.get("MODS_FIXTURE_FILE"),
                     "needs the Zenbook browser (see the module docstring)")
class Page(unittest.TestCase):
    def test_the_page_in_the_zenbook_browser(self):
        from playwright.sync_api import sync_playwright
        tmp = open(os.environ["MODS_FIXTURE_FILE"]).read()
        work, remote = os.path.join(tmp, "work"), os.path.join(tmp, "remote.git")
        port = os.environ["MODS_TEST_PORT"]
        decisions = lambda: json.load(open(os.path.join(work, "data/decisions.json")))
        remote_head = lambda: git(remote, "log", "-1", "--format=%s", "main").stdout.strip()
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(CDP)
            ctx = browser.contexts[0] if browser.contexts else browser.new_context()
            page = ctx.new_page()
            try:
                page.goto(f"http://127.0.0.1:{port}/")
                page.wait_for_selector(".item")
                alert_on = lambda: page.evaluate("document.getElementById('alert').classList.contains('on')")

                # 1. a failed save is shown, kept, and retried until it works
                failing = {"on": True}
                def handle(route):
                    if failing["on"]:
                        route.fulfill(status=500, content_type="application/json", body='{"ok": false, "error": "disk full"}')
                    else:
                        route.continue_()
                page.route("**/api/decide", handle)
                key1 = page.evaluate("mods[cur].id")
                page.keyboard.press("s")
                page.wait_for_function("document.getElementById('alert').classList.contains('on')")
                text = page.inner_text("#alert")
                self.assertIn("1 change not saved", text)
                self.assertIn("disk full", text)
                page.screenshot(path="/tmp/mods-page-failed-save.png")
                self.assertNotIn("verdict", decisions().get(key1, {}))
                failing["on"] = False
                page.wait_for_function("!document.getElementById('alert').classList.contains('on')", timeout=15000)
                self.assertEqual(decisions()[key1]["verdict"], "keep")
                page.unroute("**/api/decide")

                # 2. the server failing to push is shown, and clears once the push works
                hook = os.path.join(remote, "hooks/pre-receive")
                open(hook, "w").write("#!/bin/sh\necho rejected >&2\nexit 1\n")
                os.chmod(hook, 0o755)
                before = remote_head()
                key2 = page.evaluate("mods[cur].id")
                page.keyboard.press("d")
                page.wait_for_function("document.getElementById('alert').textContent.includes('not pushed')", timeout=40000)
                self.assertIn("Saved on this PC but not pushed to GitHub", page.inner_text("#alert"))
                page.screenshot(path="/tmp/mods-page-push-failed.png")
                os.unlink(hook)
                page.wait_for_function("!document.getElementById('alert').classList.contains('on')", timeout=60000)
                self.assertNotEqual(remote_head(), before)
                self.assertEqual(decisions()[key2]["verdict"], "skip")

                # 3. a note typed just before the page closes is kept
                key3 = page.evaluate("mods[cur].id")
                page.click("#note")
                page.keyboard.type("remember this one")
                page.goto("about:blank")  # pagehide fires at once, before the 800 ms typing pause
                deadline = time.time() + 10
                while time.time() < deadline and not decisions().get(key3, {}).get("note"):
                    time.sleep(0.2)
                self.assertEqual(decisions()[key3]["note"], "remember this one")

                # 4. every piece of text is 12px or larger, banner included
                page.goto(f"http://127.0.0.1:{port}/")
                page.wait_for_selector(".item")
                page.evaluate("() => { const a = document.getElementById('alert'); a.textContent = 'x'; a.classList.add('on'); }")
                smallest = page.evaluate("""() => {
                  let min = 99;
                  for (const el of document.querySelectorAll('body *')) {
                    if ([...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()))
                      min = Math.min(min, parseFloat(getComputedStyle(el).fontSize));
                  }
                  return min; }""")
                self.assertGreaterEqual(smallest, 12)
            finally:
                page.close()


if __name__ == "__main__":
    unittest.main()
