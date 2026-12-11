#!/usr/bin/env python3
"""Serve the mod inbox review page on 127.0.0.1:8130.

GET  /              the page
GET  /api/inbox     inbox entries, one per repo, with their verdicts
GET  /api/readme    a mod's README from GitHub, cached in memory
POST /api/decide    {id: repo, verdict: "keep" | "skip" | null} writes data/decisions.json,
                    and on keep adds the repo's mods to .claude-plugin/marketplace.json
POST /api/note      {id: repo, note} saves a freeform note beside the verdict in data/decisions.json
POST /api/flush     commit and push the pending decisions now (sent when the page closes)
POST /api/refresh   flush, then git pull
GET  /api/status    whether the last commit, pull or push failed, and what is still unpushed

Decisions are committed and pushed as one batch once the page has been
quiet for IDLE seconds, or when it closes. A failed commit, pull or push is
remembered, shown on the page and retried every RETRY seconds; the choices
stay in the data files meanwhile. Only the files in OWN go into a commit.

Every request must carry a Host of this server and, when the browser sends
an Origin, one of this server's own pages; POSTs must be application/json.
That keeps other websites (and DNS rebinding) from driving it.
"""
import datetime, json, os, subprocess, sys, threading, urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INBOX = os.path.join(ROOT, "data/inbox.json")
DECISIONS = os.path.join(ROOT, "data/decisions.json")
MARKET = os.path.join(ROOT, ".claude-plugin/marketplace.json")
PAGE = os.path.join(ROOT, "review/index.html")
PORT = int(os.environ.get("MODS_PORT", 8130))
IDLE = float(os.environ.get("MODS_IDLE", 60))    # quiet seconds before a batch is committed
RETRY = float(os.environ.get("MODS_RETRY", 60))  # seconds before a failed commit, pull or push is retried
GIT_TIMEOUT = float(os.environ.get("MODS_GIT_TIMEOUT", 90))
OWN = ["data/decisions.json", ".claude-plugin/marketplace.json"]  # the only files this server commits
HOSTS = {"mods.localhost", f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
ORIGINS = {f"http://{h}" for h in HOSTS}

lock = threading.RLock()
pending = {}  # id -> verdict, since the last successful commit
noted = set()  # ids whose note changed since the last successful commit
timer = None
readmes = {}
problem = None  # what the last commit, pull or push failed with, or None


def git(*args):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    try:
        r = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True, timeout=GIT_TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        r = subprocess.CompletedProcess(args, 124, "", f"git {args[0]} timed out after {GIT_TIMEOUT:g}s")
    print("git", *args, "->", r.returncode, (r.stdout + r.stderr).strip()[-400:], flush=True)
    return r


def why(step, r):
    lines = [l.strip() for l in (r.stderr or r.stdout).splitlines() if l.strip() and not l.startswith("hint:")]
    return f"git {step} failed: {' / '.join(lines[-2:])[:300] if lines else 'exit ' + str(r.returncode)}"


def rebasing():
    return any(os.path.isdir(os.path.join(ROOT, ".git", d)) for d in ("rebase-merge", "rebase-apply"))


def load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default


def atomic(path, write):
    """Write the file whole or not at all: a temp file beside it, flushed, then renamed over it."""
    tmp = os.path.join(os.path.dirname(path), "." + os.path.basename(path) + ".tmp")
    try:
        with open(tmp, "w") as f:
            write(f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    fd = os.open(os.path.dirname(path), os.O_RDONLY)
    try:
        os.fsync(fd)  # a failure here is raised although the new file is already in place
    finally:
        os.close(fd)


def save(path, data):
    def write(f):
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    atomic(path, write)


def read_text(path):
    return open(path).read() if os.path.exists(path) else None


def put_back(path, text):
    """Return a file to what it held before, whatever state a failed save left it in. Best effort."""
    try:
        if read_text(path) == text:
            return
        if text is None:
            os.unlink(path)
        else:
            atomic(path, lambda f: f.write(text))
    except Exception as e:
        print("could not put back", path, repr(e), file=sys.stderr, flush=True)
        if read_text(path) != text:
            raise


def source_of(repo, mod):
    if (mod.get("path") or ".") == ".":
        return {"source": "github", "repo": repo}
    return {"source": "git-subdir", "url": repo, "path": mod["path"]}


def set_listed(entry, keep):
    """The marketplace with every mod of the repo added, or taken out again on undo.

    A repo the catalogue does not know has no mods, so the repo itself is added."""
    market = load(MARKET, {"plugins": []})
    repo = entry["repo"]
    market["plugins"] = [p for p in market["plugins"] if (p["source"].get("repo") or p["source"].get("url")) != repo]
    if keep:
        owner = repo.split("/")[0]
        for mod in entry["mods"] or [{"name": entry["name"], "description": entry["description"], "url": entry["url"], "path": "."}]:
            names = {p["name"] for p in market["plugins"]}
            name = mod["name"] if mod["name"] not in names else f"{mod['name']}-{owner.lower()}"
            plugin = {
                "name": name,
                "description": mod.get("description") or "",
                "author": {"name": owner, "url": f"https://github.com/{owner}"},
                "homepage": mod["url"],
                "category": "appearance",
                "tags": ["mod"],
                "source": source_of(repo, mod),
            }
            if entry.get("license") and entry["license"] != "NOASSERTION":
                plugin["license"] = entry["license"]
            market["plugins"].append(plugin)
    return market


def subject():
    kept = sum(v == "keep" for v in pending.values())
    skipped = sum(v == "skip" for v in pending.values())
    undone = len(pending) - kept - skipped
    parts = [f"keep {kept} repo{'s' * (kept != 1)}" if kept else "",
             f"skip {skipped}" if skipped else "",
             f"take back {undone}" if undone else ""]
    text = ", ".join(p for p in parts if p).capitalize() + " from the inbox" if pending else ""
    if noted:
        text = (text + ", and " if text else "") + f"note {len(noted)} repo{'s' * (len(noted) != 1)}"
        text = text[0].upper() + text[1:]
    return text or "Save inbox choices"


def sync(pull=False):
    """Commit our own files, then pull and push. Returns None, or what went wrong. Call with the lock held.

    With nothing to commit or push it pulls only when asked to.

    A failed step leaves the choices in the files (and in pending), and the repo never mid-rebase."""
    if rebasing():
        git("rebase", "--abort")
    own = [f for f in OWN if os.path.exists(os.path.join(ROOT, f))]
    r = git("add", "--", *own)
    if r.returncode:
        return why("add", r)
    changed = git("diff", "--cached", "--quiet", "--", *own).returncode
    if changed > 1:
        return "git diff failed"
    if changed:
        # Naming the files commits only them, even when something else is staged.
        r = git("commit", "-m", subject(), "--", *own)
        if r.returncode:
            return why("commit", r)
        pending.clear()
        noted.clear()
    ahead = git("rev-list", "--count", "@{u}..HEAD")
    if not pull and ahead.returncode == 0 and ahead.stdout.strip() == "0" and not changed:
        return None
    for attempt in (1, 2):  # a second go covers someone pushing between our pull and push
        r = git("pull", "--rebase", "--autostash")
        if r.returncode:
            if rebasing():
                git("rebase", "--abort")
            return why("pull", r)
        r = git("push")
        if r.returncode == 0:
            return None
    return why("push", r)


def commit(pull=False):
    """Sync now. Returns None on success or the error text, and schedules a retry after a failure."""
    global timer, problem
    with lock:
        if timer:
            timer.cancel()
        timer = None
        problem = sync(pull)
        if problem:
            commit_later(RETRY)
        return problem


def unpushed():
    """How many commits are not on the remote yet, plus 1 if our files hold uncommitted changes."""
    with lock:
        own = [f for f in OWN if os.path.exists(os.path.join(ROOT, f))]
        dirty = git("status", "--porcelain", "--", *own).stdout.strip() != ""
        ahead = git("rev-list", "--count", "@{u}..HEAD").stdout.strip()
        return int(ahead or 0) + dirty


def decide(key, verdict):
    inbox = load(INBOX, {})
    if key not in inbox or verdict not in ("keep", "skip", None):
        return False
    with lock:
        decisions = load(DECISIONS, {})
        market = set_listed(inbox[key], verdict == "keep")
        entry = decisions.setdefault(key, {})
        if verdict:
            entry.update(verdict=verdict, at=datetime.date.today().isoformat())
        else:
            entry.pop("verdict", None)
            entry.pop("at", None)
        if not entry:
            del decisions[key]
        before = {p: read_text(p) for p in (MARKET, DECISIONS)}
        try:
            save(MARKET, market)
            save(DECISIONS, decisions)
        except BaseException:
            # A save can fail after its rename (the directory fsync), so put both files back:
            # they change together or not at all, and the page keeps the choice and retries.
            for p, text in before.items():
                put_back(p, text)
            raise
        pending[key] = verdict
        commit_later()
    return True


def note(key, text):
    if key not in load(INBOX, {}) or not isinstance(text, str):
        return False
    with lock:
        decisions = load(DECISIONS, {})
        entry = decisions.setdefault(key, {})
        if text.strip():
            entry["note"] = text
        else:
            entry.pop("note", None)
        if not entry:
            del decisions[key]
        save(DECISIONS, decisions)
        noted.add(key)
        commit_later()
    return True


def commit_later(delay=None):
    """Commit once the page has been quiet for IDLE seconds. Call with the lock held."""
    global timer
    if timer:
        timer.cancel()
    timer = threading.Timer(IDLE if delay is None else delay, commit)
    timer.daemon = True
    timer.start()


def readme(key):
    if key in readmes:
        return readmes[key]
    mod = load(INBOX, {}).get(key)
    if not mod:
        return None
    only = mod["mods"][0] if len(mod["mods"]) == 1 else {}
    folder = "" if (only.get("path") or ".") == "." else only["path"] + "/"
    tries = [folder + n for n in ("README.md", "readme.md", "Readme.md")]
    if folder:
        tries += ["README.md", "readme.md"]
    out = {"markdown": "", "base": ""}
    for path in tries:
        url = f"https://raw.githubusercontent.com/{mod['repo']}/HEAD/{path}"
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                out = {"markdown": r.read().decode("utf-8", "replace"), "base": url.rsplit("/", 1)[0] + "/",
                       "blob": f"https://github.com/{mod['repo']}/blob/HEAD/{path.rsplit('/', 1)[0] + '/' if '/' in path else ''}"}
            break
        except urllib.error.URLError:
            continue
    readmes[key] = out
    return out


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def allowed(self, post):
        """Refuse a Host that is not ours (DNS rebinding) and a request another website made."""
        if self.headers.get("Host") not in HOSTS:
            return "unknown host"
        origin = self.headers.get("Origin")
        if origin is not None and origin not in ORIGINS:
            return "foreign origin"
        if post:
            if origin is None and self.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"):
                return "foreign origin"
            if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json":
                return "content type must be application/json"
        return None

    def do_GET(self):
        refused = self.allowed(False)
        if refused:
            return self.send(403, {"error": refused})
        try:
            self.get()
        except Exception as e:
            print("GET", self.path, "failed:", repr(e), file=sys.stderr, flush=True)
            self.send(500, {"error": str(e)})

    def get(self):
        url = urllib.parse.urlparse(self.path)
        if url.path == "/":
            self.send(200, open(PAGE, "rb").read(), "text/html; charset=utf-8")
        elif url.path == "/api/inbox":
            inbox, decisions = load(INBOX, {}), load(DECISIONS, {})
            checked = git("log", "-1", "--format=%cI", "--", "data/inbox.json").stdout.strip()
            mods = [{"id": i, **m, "verdict": decisions.get(i, {}).get("verdict"),
                     "note": decisions.get(i, {}).get("note", "")} for i, m in inbox.items()]
            self.send(200, {"checked": checked, "mods": mods})
        elif url.path == "/api/status":
            self.send(200, {"error": problem, "unpushed": unpushed()})
        elif url.path == "/api/readme":
            out = readme(urllib.parse.parse_qs(url.query).get("id", [""])[0])
            self.send(200 if out is not None else 404, out or {"error": "unknown mod"})
        else:
            self.send(404, {"error": "not found"})

    def do_POST(self):
        refused = self.allowed(True)
        if refused:
            return self.send(403, {"ok": False, "error": refused})
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 1_000_000:
                return self.send(413, {"ok": False, "error": "body too large"})
            body = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(body, dict):
                raise ValueError("body must be an object")
        except ValueError as e:
            return self.send(400, {"ok": False, "error": f"bad request: {e}"})
        try:
            self.post(body)
        except Exception as e:
            print("POST", self.path, "failed:", repr(e), file=sys.stderr, flush=True)
            self.send(500, {"ok": False, "error": str(e)})

    def post(self, body):
        if self.path == "/api/decide":
            ok = decide(body.get("id"), body.get("verdict"))
            self.send(200 if ok else 400, {"ok": ok})
        elif self.path == "/api/note":
            ok = note(body.get("id"), body.get("note"))
            self.send(200 if ok else 400, {"ok": ok})
        elif self.path in ("/api/flush", "/api/refresh"):
            error = commit(pull=self.path == "/api/refresh")
            self.send(502 if error else 200, {"ok": not error, "error": error})
        else:
            self.send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        print(self.address_string(), fmt % args, flush=True)


def start():
    """Tidy what a crash may have left, then commit and push anything the last run did not."""
    for f in OWN:
        tmp = os.path.join(ROOT, os.path.dirname(f), "." + os.path.basename(f) + ".tmp")
        if os.path.exists(tmp):
            os.unlink(tmp)
    commit(pull=True)


if __name__ == "__main__":
    threading.Thread(target=start, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
