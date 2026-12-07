# -*- coding: utf-8 -*-
"""Regenerate SlipCurve's frozen tender fallback snapshot from TENDERS1.

    python3 pipeline/fallback_snapshot.py [--data-dir DIR] [--out-dir DIR]
                                          [--no-publish] [--no-geo]

WHY (Gabriel's go-ahead, main chat, 2026-12-07 14:05 PST): "lets find a
way to make it all work. agents need a way to make it work at minimum for
now. the tenders and gathering geolocations and suppliers, geolocations
+ materials are crucial to go asap." The board's fallback —
modules/tenders/tenders.json on GOSTROGIS/SLIPCURVE — was frozen at
2,059 rows generated 2026-12-04 while this repo's funnel list grew past
6,600. Whenever the funnel read fails, a reader silently lands on that
stale list. This module rebuilds the fallback FROM the same build output
the funnel publishes, so the fallback can never be older than the last
republication, and pipeline/refresh.py calls it after every build.

WHAT IT DOES
  (a) Assembles tenders.json exactly as SlipCurve's
      engine/mc-tenders.js tenders1ToPublished(index, parts, legacy)
      does: rows concatenated in part order (each part sha256- and
      count-verified against the index, the total verified), sources
      from the index's per-source counts named from the legacy source
      table (a source the legacy table does not know is named by its
      id, plus the reader's one extra name, BMMB), legacy sources the
      funnel carries no rows for appended whole, topics/linkOnly from
      the legacy envelope. The file itself keeps the established
      fallback envelope {generated, sources, topics, linkOnly, tenders}
      — no extra keys, so the fallback reader consumes it exactly as
      before. The "legacy" donor is SlipCurve's CURRENT published
      fallback, read back from SLIPCURVE main at run time: it is the
      envelope of record, and after the first regeneration it is this
      module's own previous output, which is stable (topics/linkOnly
      and the appended legacy-only source entries ride forward).
  (b) Regenerates tenders-geo.json with SlipCurve's own
      tools/tenders_geo.py build_geo — same signal order (regions ->
      buyer -> single-city -> tenant -> title), same ~15 km cluster
      rule, same carry-forward of places/failed from the previous geo
      file, same polygon sources (NRCan Atlas / TIGERweb, previous
      polygons on download failure), same site tier via the free
      geocoders, same failure isolation (a geo-stage failure leaves
      the previous geo contents unpublished-by-this-module: the caller
      is told, and only tenders.json is published — never a geo file
      built on an outage). The SlipCurve checkout is located via
      $SLIPCURVE_REPO, else the known workspace clone.
  (c) Publishes both contents to ALL FOUR SlipCurve paths —
      modules/tenders/{tenders,tenders-geo}.json and their
      byte-identical docs/modules/tenders/ mirrors — as ONE data
      commit through the GitHub Git Data API (blobs -> tree -> commit
      -> ref update; the files are several MB each, past the Contents
      API's 1 MB limit, so the Contents endpoint cannot carry them).
      No SLIPCURVE checkout is touched. Auth is the local gh login
      (GOSTROGIS), same as every other programme publish.

Unknown values stay 'n/a' / absent exactly as the funnel rows carry
them — this module assembles and geocodes, it never invents a field.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SLIPCURVE_REPO_SLUG = "GOSTROGIS/SLIPCURVE"
RAW_BASE = f"https://raw.githubusercontent.com/{SLIPCURVE_REPO_SLUG}/main"
PATHS = [
    "modules/tenders/tenders.json",
    "docs/modules/tenders/tenders.json",
    "modules/tenders/tenders-geo.json",
    "docs/modules/tenders/tenders-geo.json",
]
EXTRA_NAMES = {"bmmb": "BMMB (Quebec timber sales)"}
UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 fallback snapshot)"}


# ------------------------------------------------------------ funnel read

def load_published(data_dir: Path):
    """The published funnel list, verified the way the reader verifies
    it: every part's sha256 and row count against the index, and the
    parts' total against the index's total. Returns (index, rows) with
    rows concatenated in part order."""
    index = json.loads((data_dir / "index.json").read_text(encoding="utf-8"))
    rows: list[dict] = []
    for entry in index["parts"]:
        raw = (data_dir / entry["path"]).read_bytes()
        if len(raw) != entry["bytes"]:
            raise ValueError(f"{entry['path']}: bytes disagree with the index")
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError(f"{entry['path']}: sha256 disagrees with the index")
        part_rows = json.loads(raw.decode("utf-8"))["tenders"]
        if len(part_rows) != entry["count"]:
            raise ValueError(f"{entry['path']}: count disagrees with the index")
        rows.extend(part_rows)
    if len(rows) != index["total"]:
        raise ValueError(f"parts total {len(rows)} != index total {index['total']}")
    return index, rows


def tenders1_to_published(index: dict, rows: list[dict], legacy: dict) -> dict:
    """The Python twin of engine/mc-tenders.js tenders1ToPublished —
    keep the two in step (docs/slipcurve-integration.md). The returned
    dict is the fallback FILE envelope: the reader's assembly minus its
    runtime-only `funnel` marker."""
    legacy_by_id = {s["id"]: s for s in (legacy or {}).get("sources") or []}
    sources = []
    for src in index.get("sources") or []:
        known = legacy_by_id.get(src["id"])
        sources.append({
            "id": src["id"],
            "name": known["name"] if known else EXTRA_NAMES.get(src["id"], src["id"]),
            "status": "ok",
            "count": src["count"],
            "searchUrl": known.get("searchUrl", "") if known else "",
        })
    carried_ids = {s["id"] for s in sources}
    for src in (legacy or {}).get("sources") or []:
        if src["id"] not in carried_ids:
            sources.append(src)
    return {
        "generated": index["generated"],
        "sources": sources,
        "topics": (legacy or {}).get("topics") or [],
        "linkOnly": (legacy or {}).get("linkOnly") or [],
        "tenders": rows,
    }


# ------------------------------------------------------- current fallback

def _get_text(url: str, timeout: int = 120) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def _gh_blob_bytes(path: str) -> bytes:
    """One file's bytes from SLIPCURVE main, authenticated: the repo is
    private, so raw.githubusercontent.com cannot serve it. The Contents
    API names the blob; the Git blob endpoint carries it (the files are
    several MB, past the Contents payload limit)."""
    meta = _gh_api("GET", f"repos/{SLIPCURVE_REPO_SLUG}/contents/{path}?ref=main")
    blob = _gh_api("GET", f"repos/{SLIPCURVE_REPO_SLUG}/git/blobs/{meta['sha']}")
    return base64.b64decode(blob["content"])


def fetch_current_fallback():
    """SlipCurve's currently published fallback pair, from main: the
    legacy envelope donor and the previous geo envelope (the geo
    stage's carry-forward source)."""
    legacy = json.loads(_gh_blob_bytes(PATHS[0]).decode("utf-8"))
    try:
        previous_geo = json.loads(_gh_blob_bytes(PATHS[2]).decode("utf-8"))
    except Exception:  # noqa: BLE001 - no previous geo: the stage starts cold
        previous_geo = None
    return legacy, previous_geo


# ------------------------------------------------------------------- geo

def _slipcurve_tools() -> Path:
    candidates = []
    if os.environ.get("SLIPCURVE_REPO"):
        candidates.append(Path(os.environ["SLIPCURVE_REPO"]))
    candidates.append(Path.home() / "workspace" / "tenders-expansion"
                      / "slipcurve-apply" / "repo")
    for repo in candidates:
        if (repo / "tools" / "tenders_geo.py").exists():
            return repo / "tools"
    raise FileNotFoundError(
        "no SlipCurve checkout with tools/tenders_geo.py "
        "(set SLIPCURVE_REPO); the geo stage reuses that module verbatim")


def build_geo_for(rows, previous_geo, now):
    """SlipCurve's build_geo, failure-isolated exactly as
    tools/tenders_snapshot.py's _geo_stage isolates it: any failure
    returns None and the caller publishes no new geo file."""
    tools = _slipcurve_tools()
    if str(tools) not in sys.path:
        sys.path.insert(0, str(tools))
    import tenders_geo  # noqa: E402 - SlipCurve's own module, unmodified
    try:
        return tenders_geo.build_geo(rows, previous_geo, now)
    except Exception as exc:  # noqa: BLE001 - a geo failure is never fatal
        print(f"fallback_snapshot: geo stage failed ({type(exc).__name__}: {exc}); "
              "the previous geo file stands", file=sys.stderr)
        return None


# --------------------------------------------------------------- publish

def _gh_api(method: str, path: str, payload: dict | None = None) -> dict:
    cmd = ["gh", "api", "-X", method, path]
    stdin = None
    if payload is not None:
        cmd += ["--input", "-"]
        stdin = json.dumps(payload)
    proc = subprocess.run(cmd, input=stdin, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"gh api {method} {path} failed: {proc.stderr.strip()[:400]}")
    return json.loads(proc.stdout) if proc.stdout.strip() else {}


def publish(contents: dict[str, bytes], message: str) -> str:
    """One commit on SLIPCURVE main carrying every path in `contents`
    (path -> bytes), via the Git Data API. Returns the commit sha.
    Read-back verification is the caller's (and this module's main)."""
    ref = _gh_api("GET", f"repos/{SLIPCURVE_REPO_SLUG}/git/ref/heads/main")
    base_sha = ref["object"]["sha"]
    base = _gh_api("GET", f"repos/{SLIPCURVE_REPO_SLUG}/git/commits/{base_sha}")
    tree_items = []
    for path, raw in contents.items():
        blob = _gh_api("POST", f"repos/{SLIPCURVE_REPO_SLUG}/git/blobs",
                       {"content": base64.b64encode(raw).decode("ascii"),
                        "encoding": "base64"})
        tree_items.append({"path": path, "mode": "100644",
                           "type": "blob", "sha": blob["sha"]})
    tree = _gh_api("POST", f"repos/{SLIPCURVE_REPO_SLUG}/git/trees",
                   {"base_tree": base["tree"]["sha"], "tree": tree_items})
    commit = _gh_api("POST", f"repos/{SLIPCURVE_REPO_SLUG}/git/commits",
                     {"message": message, "tree": tree["sha"],
                      "parents": [base_sha]})
    _gh_api("PATCH", f"repos/{SLIPCURVE_REPO_SLUG}/git/refs/heads/main",
            {"sha": commit["sha"], "force": False})
    return commit["sha"]


def read_back(path: str) -> bytes:
    return _gh_blob_bytes(path)


# ------------------------------------------------------------------ main

def regenerate(data_dir: Path, out_dir: Path | None = None,
               do_publish: bool = True, do_geo: bool = True,
               now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(dt.timezone.utc)
    index, rows = load_published(data_dir)
    legacy, previous_geo = fetch_current_fallback()
    published = tenders1_to_published(index, rows, legacy)
    snap_text = json.dumps(published, ensure_ascii=False, indent=1) + "\n"

    geo = build_geo_for(rows, previous_geo, now) if do_geo else None
    geo_text = (json.dumps(geo, ensure_ascii=False, separators=(",", ":")) + "\n"
                if geo is not None else None)

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "tenders.json").write_text(snap_text, encoding="utf-8")
        if geo_text is not None:
            (out_dir / "tenders-geo.json").write_text(geo_text, encoding="utf-8")

    result = {"rows": len(rows), "generated": index["generated"],
              "placed": None, "polygons": None, "commit": None}
    if geo is not None:
        result["placed"] = geo["counts"]["placed"]
        result["polygons"] = len(geo["polygons"])

    if do_publish:
        contents = {PATHS[0]: snap_text.encode("utf-8"),
                    PATHS[1]: snap_text.encode("utf-8")}
        note = "geo regenerated"
        if geo_text is not None:
            contents[PATHS[2]] = geo_text.encode("utf-8")
            contents[PATHS[3]] = geo_text.encode("utf-8")
        else:
            note = "geo stage failed, previous geo file left in place"
        message = (f"Tenders fallback snapshot regenerated from TENDERS1 "
                   f"({len(rows)} rows, index {index['generated']}; {note})\n\n"
                   f"Generated by TENDERS1 pipeline/fallback_snapshot.py from the "
                   f"published funnel list — the fallback now matches the feed of "
                   f"record instead of the 2026-12-04 frozen snapshot. Mirrors "
                   f"under docs/ carry identical bytes.")
        sha = publish(contents, message)
        result["commit"] = sha
        # Read back from origin: every published path must serve the
        # exact bytes just committed (the docs/ mirror included).
        expect = {PATHS[0]: contents[PATHS[0]], PATHS[1]: contents[PATHS[1]]}
        if geo_text is not None:
            expect[PATHS[2]] = contents[PATHS[2]]
            expect[PATHS[3]] = contents[PATHS[3]]
        for path, want in expect.items():
            got = read_back(path)
            if got != want:
                raise RuntimeError(f"read-back mismatch on {path} after {sha}")
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=REPO_ROOT / "data",
                    help="the published funnel output (index.json + parts/)")
    ap.add_argument("--out-dir", type=Path, default=None,
                    help="also write the regenerated files here")
    ap.add_argument("--no-publish", action="store_true",
                    help="assemble (and geocode) without publishing")
    ap.add_argument("--no-geo", action="store_true",
                    help="skip the geo stage (publishes tenders.json only)")
    args = ap.parse_args(argv)
    result = regenerate(args.data_dir, out_dir=args.out_dir,
                        do_publish=not args.no_publish, do_geo=not args.no_geo)
    print(f"fallback_snapshot: {result['rows']} rows "
          f"(index generated {result['generated']}); "
          f"placed={result['placed']} polygons={result['polygons']} "
          f"commit={result['commit']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
