"""Post the query once with the job's token; keep the status, date, content type, request id and the body."""
import json, os, pathlib, urllib.error, urllib.request

number = pathlib.Path("p118/pr").read_text().strip() if pathlib.Path("p118/pr").exists() else ""
if not number:
    raise SystemExit(0)     # no pull request named yet
owner, name = os.environ["REPO"].split("/")
sent = {"query": pathlib.Path("p118/query.graphql").read_text(),
        "variables": {"owner": owner, "name": name, "number": int(number)}}
asked = urllib.request.Request("https://api.github.com/graphql", data=json.dumps(sent).encode(), method="POST",
                               headers={"Authorization": "bearer " + os.environ["TOKEN"],
                                        "Content-Type": "application/json", "User-Agent": "p118-read"})
try:
    with urllib.request.urlopen(asked, timeout=60) as answer:
        status, headers, body = answer.status, answer.headers, answer.read()
except urllib.error.HTTPError as refused:
    status, headers, body = refused.code, refused.headers, refused.read()
kept = {k: headers.get(k) for k in ("date", "content-type", "x-github-request-id")}
try:
    body = json.loads(body)
except ValueError:
    body = body.decode("utf-8", "replace")
out = pathlib.Path("p118-out")
out.mkdir()
(out / "answer.json").write_text(json.dumps({"status": status, "headers": kept, "request": sent, "body": body}, indent=1))
