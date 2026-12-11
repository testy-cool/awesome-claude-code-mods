"""Tests for the review server, the push script and the table updater.

Everything runs in a throwaway clone with a local bare repo as its "GitHub".
Run:  python3 -B -m unittest discover -s tests -v
"""
import http.client, importlib.util, json, os, shutil, signal, socket, subprocess, sys, tempfile, textwrap, time, unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWN = ["data/decisions.json", ".claude-plugin/marketplace.json"]


def sh(*cmd, cwd=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        raise AssertionError(f"{cmd} -> {r.returncode}\n{r.stdout}{r.stderr}")
    return r


def git(cwd, *args, check=True):
    return sh("git", "-C", cwd, *args, check=check)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Env(unittest.TestCase):
    """A bare remote, the clone the server runs in, and a second clone that plays the workflows."""
    server = None

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mods-test-")
        self.remote = os.path.join(self.tmp, "remote.git")
        self.work = os.path.join(self.tmp, "work")
        self.other = os.path.join(self.tmp, "other")
        sh("git", "init", "--bare", "-b", "main", self.remote)
        sh("git", "clone", "-q", REPO, self.work)
        for f in ("review/server.py", "review/index.html", "scripts/update-table.py", "scripts/push-with-retry.sh"):
            shutil.copy(os.path.join(REPO, f), os.path.join(self.work, f))
        git(self.work, "remote", "set-url", "origin", self.remote)
        for key, val in (("user.name", "Test"), ("user.email", "test@example.com")):
            git(self.work, "config", key, val)
        git(self.work, "add", "-A")
        git(self.work, "commit", "-q", "--allow-empty", "-m", "test copy of the code")  # empty on a clean clone
        git(self.work, "push", "-q", "-u", "origin", "main")
        sh("git", "clone", "-q", self.remote, self.other)
        for key, val in (("user.name", "Other"), ("user.email", "other@example.com")):
            git(self.other, "config", key, val)
        self.inbox = json.load(open(os.path.join(self.work, "data/inbox.json")))
        self.keys = list(self.inbox)

    def tearDown(self):
        self.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def hook(self, repo, name, body):
        path = os.path.join(repo, "hooks" if repo.endswith(".git") else ".git/hooks", name)
        with open(path, "w") as f:
            f.write("#!/bin/sh\n" + body + "\n")
        os.chmod(path, 0o755)

    def unhook(self, repo, name):
        os.unlink(os.path.join(repo, "hooks" if repo.endswith(".git") else ".git/hooks", name))

    # --- the server
    def start(self, idle="3600", retry="3600"):
        self.port = int(os.environ.get("MODS_TEST_PORT") or free_port())
        env = {**os.environ, "MODS_PORT": str(self.port), "MODS_IDLE": idle, "MODS_RETRY": retry,
               "MODS_GIT_TIMEOUT": "30", "PYTHONDONTWRITEBYTECODE": "1"}
        self.server = subprocess.Popen([sys.executable, "-B", os.path.join(self.work, "review/server.py")], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for _ in range(100):
            try:
                if self.req("GET", "/api/status")[0] == 200:
                    return
            except OSError:
                pass
            time.sleep(0.1)
        self.fail("server did not start")

    def stop(self, sig=signal.SIGTERM):
        if self.server and self.server.poll() is None:
            self.server.send_signal(sig)
            self.server.wait(10)
        self.server = None

    def req(self, method, path, body=None, headers=None, host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        h = {"Host": host or f"127.0.0.1:{self.port}"}
        data = None
        if body is not None:
            data = json.dumps(body)
            h["Content-Type"] = "application/json"
        h.update(headers or {})
        c.request(method, path, data, h)
        r = c.getresponse()
        raw = r.read()
        try:
            return r.status, json.loads(raw)
        except ValueError:
            return r.status, raw

    def decisions(self, repo=None):
        return json.load(open(os.path.join(repo or self.work, "data/decisions.json")))

    def remote_head(self):
        return git(self.remote, "log", "-1", "--format=%s", "main").stdout.strip()

    def assert_not_rebasing(self):
        for d in ("rebase-merge", "rebase-apply"):
            self.assertFalse(os.path.exists(os.path.join(self.work, ".git", d)), d)
        self.assertEqual(git(self.work, "status", "--porcelain", "--", *OWN).stdout.strip(), "")


class Problem1GitFailures(Env):
    def keep(self, i=0):
        key = self.keys[i]
        self.assertEqual(self.req("POST", "/api/decide", {"id": key, "verdict": "keep"})[0], 200)
        return key

    def test_failed_push_is_reported_kept_and_retried(self):
        self.start(retry="1")
        self.hook(self.remote, "pre-receive", "echo nope >&2; exit 1")
        key = self.keep()
        status, out = self.req("POST", "/api/flush", {})
        self.assertEqual(status, 502)
        self.assertFalse(out["ok"])
        self.assertIn("push", out["error"])
        st = self.req("GET", "/api/status")[1]
        self.assertIn("push", st["error"])
        self.assertGreaterEqual(st["unpushed"], 1)
        self.assertEqual(self.decisions()[key]["verdict"], "keep")  # still on disk
        before = self.remote_head()
        self.unhook(self.remote, "pre-receive")  # the automatic retry (1s) must now succeed
        for _ in range(100):
            if self.remote_head() != before:
                break
            time.sleep(0.2)
        self.assertEqual(self.remote_head(), "Keep 1 repo from the inbox")
        self.assertIsNone(self.req("GET", "/api/status")[1]["error"])
        self.assertEqual(self.req("GET", "/api/status")[1]["unpushed"], 0)
        self.assertEqual(self.decisions(self.other if git(self.other, "pull", "-q") else None)[key]["verdict"], "keep")

    def test_failed_commit_keeps_the_choice_and_the_batch_subject(self):
        self.start()
        self.hook(self.work, "pre-commit", "echo no commits today >&2; exit 1")
        self.keep(0)
        self.req("POST", "/api/decide", {"id": self.keys[1], "verdict": "skip"})
        status, out = self.req("POST", "/api/flush", {})
        self.assertEqual((status, out["ok"]), (502, False))
        self.assertIn("commit", out["error"])
        self.unhook(self.work, "pre-commit")
        status, out = self.req("POST", "/api/flush", {})
        self.assertEqual((status, out["ok"]), (200, True))
        self.assertEqual(self.remote_head(), "Keep 1 repo, skip 1 from the inbox")

    def test_flush_is_ok_when_nothing_is_wrong(self):
        self.start()
        self.assertEqual(self.req("POST", "/api/flush", {})[1], {"ok": True, "error": None})

    def test_rebase_conflict_is_aborted_and_kept_for_retry(self):
        self.start()
        key = self.keys[0]
        # The other side records a conflicting verdict for the same repo and pushes first.
        d = self.decisions(self.other)
        d[key] = {"verdict": "skip", "at": "2020-01-01"}
        json.dump(d, open(os.path.join(self.other, "data/decisions.json"), "w"), indent=2)
        git(self.other, "commit", "-qam", "other side skips it")
        git(self.other, "push", "-q")
        self.keep()
        out = self.req("POST", "/api/flush", {})[1]
        self.assertFalse(out["ok"])
        self.assertIn("pull", out["error"])
        self.assert_not_rebasing()
        self.assertEqual(self.decisions()[key]["verdict"], "keep")  # file is valid JSON with our choice, no markers
        self.assertEqual(git(self.work, "log", "-1", "--format=%s").stdout.strip(), "Keep 1 repo from the inbox")
        # Resolve by hand on the remote side (undo their commit); the retry then goes through.
        git(self.other, "reset", "-q", "--hard", "HEAD~1")
        git(self.other, "push", "-qf")
        out = self.req("POST", "/api/flush", {})[1]
        self.assertTrue(out["ok"], out)
        self.assertEqual(self.remote_head(), "Keep 1 repo from the inbox")

    def test_concurrent_push_that_does_not_conflict_is_rebased(self):
        self.start()
        open(os.path.join(self.other, "data/inbox.json"), "a").write("\n")
        git(self.other, "commit", "-qam", "Refresh the mod inbox")
        git(self.other, "push", "-q")
        self.keep()
        self.assertTrue(self.req("POST", "/api/flush", {})[1]["ok"])
        log = git(self.remote, "log", "-2", "--format=%s", "main").stdout.split("\n")
        self.assertEqual(log[:2], ["Keep 1 repo from the inbox", "Refresh the mod inbox"])

    def test_restart_mid_rebase_aborts_it(self):
        key = self.keys[0]
        d = self.decisions(self.other)
        d[key] = {"verdict": "skip", "at": "2020-01-01"}
        json.dump(d, open(os.path.join(self.other, "data/decisions.json"), "w"), indent=2)
        git(self.other, "commit", "-qam", "other side skips it")
        git(self.other, "push", "-q")
        d = self.decisions()
        d[key] = {"verdict": "keep", "at": "2020-02-02"}
        json.dump(d, open(os.path.join(self.work, "data/decisions.json"), "w"), indent=2)
        git(self.work, "commit", "-qam", "local keep")
        self.assertNotEqual(git(self.work, "pull", "--rebase", check=False).returncode, 0)
        self.assertTrue(os.path.isdir(os.path.join(self.work, ".git/rebase-merge")))
        self.start()
        for _ in range(50):
            if not os.path.isdir(os.path.join(self.work, ".git/rebase-merge")):
                break
            time.sleep(0.2)
        self.assert_not_rebasing()

    def test_choices_left_on_disk_when_the_server_died_are_pushed_on_restart(self):
        self.start()
        key = self.keep()
        self.stop(signal.SIGKILL)  # before any commit
        self.assertNotEqual(self.remote_head(), "Save inbox choices")
        self.start()
        for _ in range(100):
            if self.remote_head() == "Save inbox choices":
                break
            time.sleep(0.2)
        self.assertEqual(self.remote_head(), "Save inbox choices")
        self.assertEqual(self.decisions(self.other if git(self.other, "pull", "-q") else None)[key]["verdict"], "keep")


class Problem1TwoFiles(Env):
    def test_a_failure_at_any_step_of_either_save_leaves_both_files_as_they_were(self):
        server = load_module("server_two_files", os.path.join(self.work, "review/server.py"))
        paths = [os.path.join(self.work, f) for f in OWN]
        before = [open(p).read() for p in paths]
        real = {"dump": server.json.dump, "fsync": server.os.fsync, "replace": server.os.replace}
        key = self.keys[0]
        # Each save (marketplace first, then decisions) does: write, fsync of the file, rename, fsync of the directory.
        steps = ("write", "fsync", "rename", "directory fsync")
        for save_no in (1, 2):
            for step in steps:
                count = {"dump": 0, "fsync": 0, "replace": 0}

                def tick(kind, fn, target, count=count):
                    def wrapper(*a, **kw):
                        count[kind] += 1
                        if count[kind] == target:
                            raise OSError(f"injected {kind} failure")
                        return fn(*a, **kw)
                    return wrapper

                kind, target = {"write": ("dump", save_no), "fsync": ("fsync", 2 * save_no - 1),
                                "rename": ("replace", save_no), "directory fsync": ("fsync", 2 * save_no)}[step]
                setattr(server.json if kind == "dump" else server.os, kind, tick(kind, real[kind], target))
                try:
                    with self.assertRaises(OSError, msg=f"save {save_no}, {step}"):
                        server.decide(key, "keep")
                finally:
                    for name, fn in real.items():
                        setattr(server.json if name == "dump" else server.os, name, fn)
                    if server.timer:
                        server.timer.cancel()
                self.assertEqual([open(p).read() for p in paths], before, f"save {save_no}, {step}")
                self.assertEqual(server.pending, {}, f"save {save_no}, {step}")
                self.assertEqual([f for f in os.listdir(os.path.join(self.work, "data")) if f.endswith(".tmp")], [])
        # and once the disk works again the same choice goes through, in both files
        self.assertTrue(server.decide(key, "keep"))
        server.timer.cancel()
        self.assertEqual(self.decisions()[key]["verdict"], "keep")
        self.assertIn(key, open(paths[0]).read())

    def test_over_http_a_failed_second_write_is_a_500_and_the_files_match(self):
        self.start()
        data = os.path.join(self.work, "data")
        before = [open(os.path.join(self.work, f)).read() for f in OWN]
        # decisions.json is read-only, so the marketplace write succeeds and the second one fails.
        os.chmod(os.path.join(data, "decisions.json"), 0o444)
        os.chmod(data, 0o555)  # the temp file cannot be created in data/; the marketplace lives elsewhere
        try:
            if os.access(data, os.W_OK):
                self.skipTest("running as a user who ignores directory permissions")
            s, out = self.req("POST", "/api/decide", {"id": self.keys[0], "verdict": "keep"})
        finally:
            os.chmod(data, 0o755)
            os.chmod(os.path.join(data, "decisions.json"), 0o644)
        self.assertEqual(s, 500)
        self.assertEqual([open(os.path.join(self.work, f)).read() for f in OWN], before)
        self.assertEqual(git(self.work, "status", "--porcelain", "--", *OWN).stdout.strip(), "")


class Problem3OnlyOwnFiles(Env):
    def test_staged_strangers_are_not_committed_or_pushed(self):
        self.start()
        open(os.path.join(self.work, "stray.txt"), "w").write("secret\n")
        git(self.work, "add", "stray.txt")
        open(os.path.join(self.work, "README.md"), "a").write("\nlocal edit\n")
        git(self.work, "add", "README.md")
        self.req("POST", "/api/decide", {"id": self.keys[0], "verdict": "keep"})
        self.assertTrue(self.req("POST", "/api/flush", {})[1]["ok"])
        files = set(git(self.work, "show", "--name-only", "--format=", "HEAD").stdout.split())
        self.assertEqual(files, set(OWN))
        self.assertEqual(set(git(self.remote, "show", "--name-only", "--format=", "main").stdout.split()), set(OWN))
        staged = git(self.work, "diff", "--cached", "--name-only").stdout.split()
        self.assertIn("stray.txt", staged)  # still staged here, untouched
        self.assertNotIn("stray.txt", git(self.remote, "ls-tree", "-r", "--name-only", "main").stdout)


class Problem2Origin(Env):
    def setUp(self):
        super().setUp()
        self.start()
        self.key = self.keys[0]

    def assert_refused(self, status, **kw):
        s, out = self.req("POST", "/api/decide", {"id": self.key, "verdict": "keep"}, **kw)
        self.assertEqual(s, 403, out)
        self.assertEqual(git(self.work, "status", "--porcelain", "--", *OWN).stdout.strip(), "")  # nothing written

    def test_foreign_origin_is_refused(self):
        self.assert_refused(0, headers={"Origin": "http://evil.example"})
        self.assert_refused(0, headers={"Origin": "null"})
        self.assert_refused(0, headers={"Origin": f"http://localhost:{self.port + 1}"})

    def test_text_plain_post_without_preflight_is_refused(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port)
        c.request("POST", "/api/decide", json.dumps({"id": self.key, "verdict": "keep"}),
                  {"Host": f"127.0.0.1:{self.port}", "Content-Type": "text/plain", "Origin": "http://evil.example"})
        self.assertEqual(c.getresponse().status, 403)
        c = http.client.HTTPConnection("127.0.0.1", self.port)  # right origin, wrong type: still refused
        c.request("POST", "/api/decide", json.dumps({"id": self.key, "verdict": "keep"}),
                  {"Host": f"127.0.0.1:{self.port}", "Content-Type": "text/plain"})
        self.assertEqual(c.getresponse().status, 403)
        self.assertEqual(git(self.work, "status", "--porcelain", "--", *OWN).stdout.strip(), "")

    def test_cross_site_fetch_without_origin_header_is_refused(self):
        self.assert_refused(0, headers={"Sec-Fetch-Site": "cross-site"})

    def test_rebinding_host_is_refused_for_post_and_get(self):
        self.assert_refused(0, host="evil.example")
        self.assert_refused(0, host=f"evil.example:{self.port}")
        self.assertEqual(self.req("GET", "/api/inbox", host="evil.example")[0], 403)
        self.assertEqual(self.req("GET", "/", host="mods.evil.example")[0], 403)

    def test_the_real_hosts_and_origins_work(self):
        for host, origin in ((f"127.0.0.1:{self.port}", f"http://127.0.0.1:{self.port}"),
                             (f"localhost:{self.port}", f"http://localhost:{self.port}"),
                             ("mods.localhost", "http://mods.localhost"),
                             ("mods.localhost", None)):
            h = {"Origin": origin} if origin else {}
            self.assertEqual(self.req("POST", "/api/decide", {"id": self.key, "verdict": "keep"}, headers=h, host=host)[0], 200, host)
            self.assertEqual(self.req("GET", "/", host=host)[0], 200)
        self.assertEqual(self.decisions()[self.key]["verdict"], "keep")

    def test_bad_json_is_a_400_not_a_crash(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port)
        c.request("POST", "/api/decide", "{nope", {"Host": f"127.0.0.1:{self.port}", "Content-Type": "application/json"})
        self.assertEqual(c.getresponse().status, 400)
        self.assertEqual(self.req("GET", "/api/status")[0], 200)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Problem4AtomicSave(Env):
    def test_error_during_save_leaves_the_old_file_and_no_temp(self):
        server = load_module("server_under_test", os.path.join(self.work, "review/server.py"))
        path = os.path.join(self.work, "data/decisions.json")
        before = open(path).read()
        real = server.json.dump

        def half(data, f, **kw):
            f.write('{"half": ')
            f.flush()
            raise OSError("disk full")

        server.json.dump = half
        try:
            with self.assertRaises(OSError):
                server.save(path, {"new": 1})
        finally:
            server.json.dump = real
        self.assertEqual(open(path).read(), before)
        self.assertEqual([f for f in os.listdir(os.path.dirname(path)) if f.endswith(".tmp")], [])

    def test_hard_kill_in_the_middle_of_a_write_leaves_the_old_file(self):
        path = os.path.join(self.work, "data/decisions.json")
        before = open(path).read()
        code = textwrap.dedent(f"""
            import importlib.util, os, sys
            sys.dont_write_bytecode = True
            spec = importlib.util.spec_from_file_location("s", {os.path.join(self.work, "review/server.py")!r})
            s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
            def half(data, f, **kw):
                f.write('{{"half": '); f.flush(); os._exit(9)   # power cut
            s.json.dump = half
            s.save({path!r}, {{"new": 1}})
        """)
        r = subprocess.run([sys.executable, "-B", "-c", code])
        self.assertEqual(r.returncode, 9)
        self.assertEqual(open(path).read(), before)
        json.loads(before)
        leftovers = [f for f in os.listdir(os.path.dirname(path)) if f.endswith(".tmp")]
        self.assertEqual(len(leftovers), 1)  # the crash left its temp file ...
        self.start()  # ... and the next start tidies it
        self.assertEqual([f for f in os.listdir(os.path.dirname(path)) if f.endswith(".tmp")], [])
        self.assertEqual(open(path).read(), before)

    def test_a_failed_save_is_a_500_and_nothing_is_pending(self):
        self.start()
        os.chmod(os.path.join(self.work, "data"), 0o555)  # cannot create the temp file
        try:
            if os.access(os.path.join(self.work, "data"), os.W_OK):
                self.skipTest("running as a user who ignores directory permissions")
            s, out = self.req("POST", "/api/decide", {"id": self.keys[0], "verdict": "keep"})
        finally:
            os.chmod(os.path.join(self.work, "data"), 0o755)
        self.assertEqual(s, 500)
        self.assertFalse(out["ok"])
        self.assertEqual(self.req("POST", "/api/flush", {})[1]["ok"], True)
        self.assertEqual(git(self.work, "status", "--porcelain", "--", *OWN).stdout.strip(), "")


class Problem6Workflows(Env):
    script = "scripts/push-with-retry.sh"

    def run_script(self, repo, wait="0"):
        return subprocess.run(["bash", os.path.join(repo, self.script), "origin", "main"], cwd=repo,
                              capture_output=True, text=True, env={**os.environ, "PUSH_RETRY_WAIT": wait})

    def commit_in(self, repo, name, text):
        open(os.path.join(repo, name), "w").write(text)
        git(repo, "add", name)
        git(repo, "commit", "-qm", f"add {name}")

    def test_push_survives_a_concurrent_push(self):
        self.commit_in(self.other, "from-server.txt", "x")
        git(self.other, "push", "-q")  # the server pushed while the workflow was running
        self.commit_in(self.work, "from-workflow.txt", "y")
        self.assertEqual(git(self.work, "push", check=False).returncode, 1)  # a plain push fails, as the workflows did
        r = self.run_script(self.work)
        self.assertEqual(r.returncode, 0, r.stderr)
        files = git(self.remote, "ls-tree", "-r", "--name-only", "main").stdout
        self.assertIn("from-server.txt", files)
        self.assertIn("from-workflow.txt", files)

    def test_push_retries_when_the_remote_moves_during_the_attempt(self):
        # The first push is rejected by a hook (as if someone pushed just before it); the second goes through.
        self.commit_in(self.work, "late.txt", "z")
        counter = os.path.join(self.tmp, "count")
        self.hook(self.remote, "pre-receive", f'n=$(cat {counter} 2>/dev/null || echo 0); echo $((n+1)) > {counter}; [ "$n" -ge 1 ] || exit 1')
        r = self.run_script(self.work)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("retrying", r.stderr)
        self.assertIn("late.txt", git(self.remote, "ls-tree", "-r", "--name-only", "main").stdout)

    def test_a_real_conflict_fails_cleanly(self):
        self.commit_in(self.other, "same.txt", "one")
        git(self.other, "push", "-q")
        self.commit_in(self.work, "same.txt", "two")
        r = self.run_script(self.work)
        self.assertNotEqual(r.returncode, 0)
        for d in ("rebase-merge", "rebase-apply"):
            self.assertFalse(os.path.exists(os.path.join(self.work, ".git", d)))

    def test_endless_rejection_gives_up(self):
        self.commit_in(self.work, "never.txt", "z")
        self.hook(self.remote, "pre-receive", "exit 1")
        r = self.run_script(self.work)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("failed after 5", r.stderr)

    def test_one_bad_repo_is_skipped_not_fatal(self):
        mod = load_module("update_table_under_test", os.path.join(self.work, "scripts/update-table.py"))
        market = json.load(open(os.path.join(self.work, ".claude-plugin/marketplace.json")))
        repos = [(p["source"].get("repo") or p["source"]["url"]) for p in market["plugins"]]
        bad = repos[0]
        bad_name = market["plugins"][0]["name"]
        readme_path = os.path.join(self.work, "README.md")
        old = open(readme_path).read()
        import re
        old_row = re.search(r"^\| \[%s\]\(.*$" % re.escape(bad_name), old, re.M).group(0)

        def fake(repo):
            if repo == bad:
                raise RuntimeError("HTTP 404")
            return {"stargazers_count": 4242, "pushed_at": "2026-12-11T00:00:00Z"}

        mod.repo_info = fake
        mod.main()
        new = open(readme_path).read()
        self.assertIn("★ 4242 | 2026-12-11", new)
        new_row = re.search(r"^\| \[%s\]\(.*$" % re.escape(bad_name), new, re.M).group(0)
        self.assertEqual(new_row, old_row)  # kept its previous stars and date
        self.assertEqual(len(re.findall(r"^\| \[", new, re.M)), len(market["plugins"]))  # every mod still has its row


if __name__ == "__main__":
    unittest.main()
