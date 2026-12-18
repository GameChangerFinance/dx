#!/usr/bin/env python3
"""Save every file of a DX namespace into ./data/<namespace>/<assetName>/<policyId>/<path>.

Finds the disks <ns>, <ns>.1, <ns>.2 … with one search per disk (stops after 3 empty disks in a row), then
downloads each file one at a time with a pause between requests, so the server is never burst.
Writes data/<namespace>/index.json with every URI, its size and its SHA-512.
Use for testing purposes, to migrate from broken sandboxes during development.

Usage: python3 tools/dump-namespace.py [namespace] [--server URL] [--pause SECONDS]
"""
import argparse, hashlib, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error

p = argparse.ArgumentParser()
p.add_argument("ns", nargs="?", default="dx")
p.add_argument("--server", default="https://preprod-gcfs.onrender.com")
p.add_argument("--pause", type=float, default=0.7)
p.add_argument("--out", default="data")
a = p.parse_args()

URI = re.compile(r"^gcfs://([0-9a-f]{56})\.([^@/]{1,64})@latest://([^?#]+)$")
SEG = re.compile(r"^[A-Za-z0-9._@\-]+$")

def get(url, tries=4):
    wait = 2
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "dx-dump"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if (e.code < 500 and e.code != 429) or i == tries - 1: raise  # 429 and 5xx: wait and try again
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1: raise
        time.sleep(wait); wait *= 2

def search(q):
    url = f"{a.server}/search/?format=uri&query={urllib.parse.quote(json.dumps(q, separators=(',', ':')))}"
    j = json.loads(get(url))
    time.sleep(a.pause)
    return [x for x in j.get("items", []) if isinstance(x, str)]

def disks():
    names, empty, n = [], 0, 0
    while empty < 3:
        name = a.ns if n == 0 else f"{a.ns}.{n}"
        items = search([{"assetName": name}])
        print(f"disk {name}: {len(items)} files", flush=True)
        if items: names.append((name, items)); empty = 0
        else: empty += 1
        n += 1
    return names

root = os.path.join(a.out, a.ns)
index, failed = [], []
for asset, items in disks():
    for uri in sorted(set(items)):
        m = URI.match(uri)
        if not m or m[2] != asset:
            print("skip (bad address):", uri); continue
        policy, path = m[1], m[3]
        segs = path.split("/")
        if any(s in ("", ".", "..") or not SEG.match(s) for s in segs):
            print("skip (unsafe path):", uri); continue
        dest = os.path.join(root, asset, policy, *segs)
        url = f"{a.server}/gcfs/{policy}/{urllib.parse.quote(asset)}/latest/" + "/".join(urllib.parse.quote(s) for s in segs)
        try:
            b = get(url)
        except Exception as e:
            print("FAILED:", uri, e, flush=True); failed.append(uri); time.sleep(a.pause); continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f: f.write(b)
        index.append({"uri": uri, "asset": asset, "policyId": policy, "path": path, "bytes": len(b),
                      "sha512": hashlib.sha512(b).hexdigest()})
        print(f"{len(index):4d} {asset} {policy[:8]}… {path} ({len(b)} B)", flush=True)
        time.sleep(a.pause)

os.makedirs(root, exist_ok=True)
with open(os.path.join(root, "index.json"), "w") as f:
    json.dump({"namespace": a.ns, "server": a.server, "savedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "files": index, "failed": failed}, f, indent=1)
print(f"done: {len(index)} saved, {len(failed)} failed")
sys.exit(1 if failed else 0)
