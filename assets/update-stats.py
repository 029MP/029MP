"""Refresh the README graphic from public GitHub REST data. Preserve the previous asset on failure."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape
from collections import Counter

def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "MmDoo-profile"}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=20) as res:
        return json.load(res)

def draw(repos, stars, followers, languages, updated):
    def text(x, y, value, size, color):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(str(value))}</text>'
    rows = "".join(text(x, 51, label, 16, "#94a3b8") + text(x, 96, value, 35, "#e6edf3") for x, label, value in [(34,"Public repositories",repos),(353,"Repository stars",stars),(690,"Followers",followers)])
    rows += text(34, 147, "Languages by code volume  /  " + (" · ".join(languages[:5]) or "No public language data"), 16, "#5eead4")
    rows += text(34, 184, "Public GitHub snapshot  /  " + updated[:10] + " UTC", 13, "#94a3b8")
    image = '<svg xmlns="http://www.w3.org/2000/svg" width="950" height="210" viewBox="0 0 950 210"><rect width="950" height="210" rx="8" fill="#111820"/><g font-family="monospace">' + rows + '</g></svg>\n'
    target = Path(__file__).with_name("github-stats.svg")
    tmp = target.with_suffix(".tmp")
    tmp.write_text(image, encoding="utf8")
    tmp.replace(target)

def refresh():
    user = get("/users/029MP")
    repos = []
    page = 1
    while True:
        batch = get(f"/users/029MP/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r["private"])
        if len(batch) < 100:
            break
        page += 1
    languages = Counter()
    for repo in repos:
        if not repo["fork"]:
            languages.update(get("/repos/" + repo["full_name"] + "/languages"))
    draw(len(repos), sum(r["stargazers_count"] for r in repos), user["followers"], [name for name, _ in languages.most_common()], datetime.now(timezone.utc).isoformat())

if __name__ == "__main__":
    refresh()
