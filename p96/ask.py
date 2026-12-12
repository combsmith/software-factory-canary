"""Trial P-96: two chat asks of Kimi K3.1's global Bedrock profile through software-factory's own transport.

    python3 -I p96/ask.py SF_CHECKOUT OUT_DIR

Ask 1 is the advise step's own read (harness.advise.one, the kimi reader of config/harness.json moved to Bedrock's
host and profile). Ask 2 is the same read with an output cap of 512, to see a finish at the cap. Every answer, as
adapters/azure.Live returns it, is written to OUT_DIR/raw.json, which the workflow redacts before anything uploads it.
The key is read from the environment, handed to the transport alone, and never printed or written.
"""
import hashlib
import json
import os
import pathlib
import sys
import time

SF = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(SF))

from adapters import advice, azure      # noqa: E402
from harness import advise, shared      # noqa: E402

HOST = "bedrock-runtime.us-west-2.amazonaws.com"
PROFILE = "global.moonshotai.kimi-k3.1"
HERE = pathlib.Path(__file__).resolve().parent

key = os.environ.pop("ADVISORY_BEDROCK_KEY", "")
OUT.mkdir(parents=True, exist_ok=True)
if not key:
    print("P-96: no ADVISORY_BEDROCK_KEY in this job's environment; nothing was sent")
    sys.exit(1)

frames = []
_framed = azure._framed


def framed(headers):
    """Notes how each answer was framed, by header names and the two framing headers alone."""
    frames.append({"header_names": sorted({k.lower() for k in headers.keys()}),
                   "content_length_given": any(k.lower() == "content-length" for k in headers.keys()),
                   "transfer_encoding": [v for k, v in headers.items() if k.lower() == "transfer-encoding"]})
    return _framed(headers)


azure._framed = framed
exchanges = []


class Recorded:
    """adapters/azure.Live, with each request and what it returned noted."""

    def __init__(self, host, secret, seconds):
        self.live, self.seconds = azure.Live(host, secret, seconds), seconds

    def send(self, req):
        began, at = time.monotonic(), time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        entry = {"at": at, "wait_limit_s": self.seconds, "request": req}
        exchanges.append(entry)
        try:
            answer = self.live.send(req)
        except azure.Unanswered as err:
            entry.update(refused=str(err), seconds=round(time.monotonic() - began, 1))
            raise
        entry.update(answer=answer, seconds=round(time.monotonic() - began, 1), frame=frames[-1] if frames else None)
        return answer


config = json.loads((SF / "config" / "harness.json").read_text())
diff = (HERE / "change.diff").read_text()
code = os.urandom(16).hex()
told_text = SF.joinpath(*advise.INSTRUCTION).read_text(encoding="utf-8") + advise.CODED % code
prompt = (told_text, advise.DATA % {"code": code, "rules": "(none was read)", "diff": diff})
results = []
for name, cap, seconds in (("whole", None, 900), ("capped", 512, 300)):
    reader = dict(config["readers"]["kimi"], host=HOST, deployment=PROFILE, seconds=seconds)
    if cap:
        reader["output_tokens"] = cap
    told = {"run": "r_P96TRIAL", "release": "factory/v0.1.21", "lens": "kimi",
            "content_id": "sha256:" + hashlib.sha256(diff.encode()).hexdigest(), "changed_paths": ["p96/retry.py"],
            "api": reader["api"], "deployment": reader["deployment"], "model": reader["model"],
            "effort": advise.effort_of(reader, ["p96/retry.py"]), "characters": config["texts"]["characters"],
            "usd_per_million": reader["usd_per_million"]}
    first = len(exchanges)
    result = advise.one(reader, told, prompt, None, ("bedrock", key), time.monotonic() + seconds, [], Recorded,
                        time.monotonic, time.sleep, [])
    asked = exchanges[first:]
    named = None
    for entry in asked:
        body = (entry.get("answer") or {}).get("body")
        if isinstance(body, dict) and isinstance(body.get("model"), str):
            named = body["model"]
    # The Result the same last answer gives a reader pinned to the model the answer named: no request is sent.
    repinned = None
    if named and asked and "answer" in asked[-1]:
        repinned = advice.read(dict(told, model=named), asked[-1]["answer"], len(asked), 1.0, shared.SCHEMAS, 0)
    results.append({"ask": name, "output_cap": reader["output_tokens"], "effort": told["effort"],
                    "pinned_model": reader["model"], "answer_named": named, "result": result,
                    "result_if_pinned_to_answer": repinned, "exchanges": asked})
    for entry in asked:
        body = (entry.get("answer") or {}).get("body")
        usage = body.get("usage") if isinstance(body, dict) else None
        choice = (body.get("choices") or [{}])[0] if isinstance(body, dict) else {}
        print("P-96 %s: status %s, %s s, model %r, finish_reason %r, usage %s, refused %r, frame %s" % (
            name, (entry.get("answer") or {}).get("status"), entry.get("seconds"), named,
            choice.get("finish_reason") if isinstance(choice, dict) else None, json.dumps(usage),
            entry.get("refused"), json.dumps(entry.get("frame"))))
    print("P-96 %s: Result %s, %s; pinned to the answer's model: %s" % (
        name, result.get("status"), result.get("reason"),
        None if repinned is None else "%s, %s" % (repinned.get("status"), repinned.get("reason"))))
    print("P-96 %s: usage in the Result %s" % (name, json.dumps(result.get("usage"))))

prompt_sha = hashlib.sha256("".join(prompt).encode()).hexdigest()
(OUT / "raw.json").write_text(json.dumps({"host": HOST, "profile": PROFILE, "sf_head": os.environ.get("SF_HEAD"),
                                          "prompt_sha256": prompt_sha, "prompt_bytes": len("".join(prompt).encode()),
                                          "asks": results}, indent=1))
