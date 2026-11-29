#!/usr/bin/env python3
"""Personal Brand OS, Claude's side. Talks to the `ingest` edge function with the secret in ../.env.

  python3 tools/pbos.py list <col>                 every doc in a collection as JSON lines (id + data)
  python3 tools/pbos.py golist                     posts waiting for Anton's "go" (ideas with schedule.status queued)
  python3 tools/pbos.py set <col> <id> <json|@file> replace a doc
  python3 tools/pbos.py update <col> <id> <json|@file> merge fields into a doc
  python3 tools/pbos.py delete <col> <id>
  python3 tools/pbos.py upload <local file> <media path>   e.g. img/taste.jpg or v/<round>/<file>.mp4
  python3 tools/pbos.py import <dir>               load an export of <col>/<id>.json files (ArtifactData out_dir)

Media is referenced in docs as "sb:<media path>"; the app turns it into a short-lived signed URL.
"""
import json
import mimetypes
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FN = "https://njrlvzlkhpouhltvftho.supabase.co/functions/v1/ingest"


def secret():
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("PBOS_INGEST_SECRET="):
            return line.split("=", 1)[1].strip()
    sys.exit("PBOS_INGEST_SECRET missing from .env")


def call(method, query="", body=None, ctype="application/json"):
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
    req = urllib.request.Request(FN + query, data=data, method=method, headers={"x-pbos-secret": secret(), "Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read() or b"null")


def load(arg):
    return json.loads(pathlib.Path(arg[1:]).read_text()) if arg.startswith("@") else json.loads(arg)


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "list":
        for row in call("GET", "?col=" + a[1]):
            print(json.dumps({"id": row["id"], **row["data"]}, ensure_ascii=False))
    elif cmd == "golist":
        for row in call("GET", "?col=ideas"):
            s = (row["data"].get("schedule") or {})
            if s.get("status") == "queued":
                print(json.dumps({"id": row["id"], "title": row["data"].get("title"), **s}, ensure_ascii=False))
    elif cmd in ("set", "update"):
        print(call("POST", body={"op": cmd, "col": a[1], "id": a[2], "data": load(a[3])}))
    elif cmd == "delete":
        print(call("POST", body={"op": "delete", "col": a[1], "id": a[2]}))
    elif cmd == "upload":
        f = pathlib.Path(a[1])
        print(call("PUT", "?path=" + a[2], f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream"))
    elif cmd == "import":
        n = 0
        for f in sorted(pathlib.Path(a[1]).glob("*/*.json")):
            data = json.loads(f.read_text())
            for k in ("id", "version", "_version"):
                data.pop(k, None)
            call("POST", body={"op": "set", "col": f.parent.name, "id": f.stem, "data": data})
            n += 1
        print(f"imported {n} docs")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
