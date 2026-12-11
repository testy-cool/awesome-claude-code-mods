#!/usr/bin/env python3
"""Rebuild the mod tables in README.md from .claude-plugin/marketplace.json.

Each mod's row gets its star count and the date of its last push, read from
the GitHub API. Set GITHUB_TOKEN to avoid the low anonymous rate limit.

A repo that cannot be looked up is skipped: its row keeps the stars and date
the README already shows for it (or dashes if it has none), and the rest of
the table is rebuilt as usual.
"""
import json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START, END = "<!-- mods:start -->", "<!-- mods:end -->"


def repo_info(repo):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}")
    req.add_header("Accept", "application/vnd.github+json")
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def old_rows(readme):
    """Stars and last update already in the README, by mod name."""
    rows = {}
    for m in re.finditer(r"^\| \[(.+?)\]\(.*?\) \|.* \| ★ (\d+) \| (\S+) \|$", readme, re.M):
        rows[m.group(1)] = (int(m.group(2)), m.group(3))
    return rows


def main():
    path = os.path.join(ROOT, "README.md")
    readme = open(path).read()
    before = old_rows(readme)
    infos = {}
    market = json.load(open(os.path.join(ROOT, ".claude-plugin/marketplace.json")))
    by_category = {}
    for mod in market["plugins"]:
        by_category.setdefault(mod.get("category", "other"), []).append(mod)

    out = []
    for category in sorted(by_category):
        out += [f"### {category.capitalize()}", "", "| Mod | What it does | Stars | Last update |", "|-----|--------------|------:|-------------|"]
        rows = []
        for mod in by_category[category]:
            source = mod["source"]
            repo = source.get("repo") or source["url"]
            link = mod.get("homepage") or f"https://github.com/{repo}"
            try:
                if repo not in infos:
                    info = repo_info(repo)
                    infos[repo] = (int(info["stargazers_count"]), info["pushed_at"][:10])
                stars, pushed = infos[repo]
            except Exception as e:  # one bad lookup must not stop the rebuild
                print(f"::warning::skipped {repo}: {e!r}", file=sys.stderr)
                stars, pushed = before.get(mod["name"], (None, "—"))
            rows.append((stars or 0, f"| [{mod['name']}]({link}) | {mod['description']} | ★ {'—' if stars is None else stars} | {pushed} |"))
        out += [row for _, row in sorted(rows, key=lambda r: -r[0])] + [""]

    table = "\n".join(out).rstrip()
    readme = re.sub(f"{re.escape(START)}.*?{re.escape(END)}", f"{START}\n{table}\n{END}", readme, flags=re.S)
    open(path, "w").write(readme)


if __name__ == "__main__":
    main()
