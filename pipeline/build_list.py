# -*- coding: utf-8 -*-
"""Build the TENDERS1 published list from per-source row files.

    python3 pipeline/build_list.py INPUT_DIR OUTPUT_DIR

INPUT_DIR holds one JSON file per source: {"source": "<id>", "fetchedAt": iso,
"rows": [standard tender rows]}. Every row is tagged by classify.py (tagging
only — nothing is dropped except exact duplicate ids within a source and
rows whose closing date has passed, which is the board's existing
still-open rule, not a scope filter).

Output (the mirror funnel SlipCurve reads):
  OUTPUT_DIR/index.json   light index: generated, total, per-source counts,
                          job-type distribution, part list with bytes+sha256
  OUTPUT_DIR/parts/part-NNN.json   {"source": ..., "tenders": [...]} shards,
                          split at ~3.5 MB like the SUPPLIERS feed parts.
"""
from __future__ import annotations

import collections
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import classify_all  # noqa: E402

PART_LIMIT = 3_500_000


def still_open(row: dict, now: dt.datetime) -> bool:
    closes = row.get("closes")
    if not closes:
        return True
    try:
        moment = dt.datetime.fromisoformat(str(closes).replace("Z", "+00:00"))
    except ValueError:
        return True
    if moment.tzinfo is None:
        # Standing treatment for a closes with no offset: read as
        # UTC. An offset-aware closes (the browser-lane stores carry
        # one since the 2026-12-09 fix — _common.zoned_iso) compares
        # at its true instant instead of shedding hours early.
        moment = moment.replace(tzinfo=dt.timezone.utc)
    return moment >= now


def build(input_dir: Path, output_dir: Path, now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(dt.timezone.utc)
    parts_dir = output_dir / "parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    for old in parts_dir.glob("part-*.json"):
        old.unlink()
    sources_meta, parts, total = [], [], 0
    job_counter: collections.Counter = collections.Counter()
    buf: list[dict] = []
    buf_bytes = 2

    def flush():
        nonlocal buf, buf_bytes
        if not buf:
            return
        name = "part-%03d.json" % (len(parts) + 1)
        payload = json.dumps({"tenders": buf}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        (parts_dir / name).write_bytes(payload)
        parts.append({"path": "parts/" + name, "bytes": len(payload),
                      "sha256": hashlib.sha256(payload).hexdigest(), "count": len(buf)})
        buf, buf_bytes = [], 2

    for path in sorted(input_dir.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        raw_rows = doc.get("rows") or []
        for r in raw_rows:
            # Some readers emit mentions as plain strings; the shared
            # classifier reads the {key,label,quotes} shape. Normalize
            # here, once, so no reader can break the build.
            if isinstance(r, dict):
                r["mentions"] = [
                    m if isinstance(m, dict) else {"key": "note", "label": "Note", "quotes": [str(m)]}
                    for m in (r.get("mentions") or [])]
        rows = classify_all(raw_rows)
        seen, kept = set(), []
        for r in rows:
            if r.get("id") in seen or not still_open(r, now):
                continue
            seen.add(r.get("id"))
            kept.append(r)
            for jt in r.get("jobTypes") or ["other"]:
                job_counter[jt] += 1
        sources_meta.append({"id": doc.get("source") or path.stem,
                             "fetchedAt": doc.get("fetchedAt") or "",
                             "count": len(kept),
                             "carried": bool(doc.get("carried"))})
        total += len(kept)
        for r in kept:
            size = len(json.dumps(r, ensure_ascii=False).encode("utf-8")) + 1
            if buf and buf_bytes + size > PART_LIMIT:
                flush()
            buf.append(r)
            buf_bytes += size
    flush()
    index = {"generated": now.astimezone(dt.timezone.utc).isoformat(timespec="seconds"),
             "total": total, "sources": sources_meta,
             "jobTypeCounts": dict(job_counter.most_common()),
             "parts": parts}
    (output_dir / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return index


if __name__ == "__main__":
    idx = build(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"total={idx['total']} parts={len(idx['parts'])} sources={len(idx['sources'])}")
    for s in idx["sources"]:
        print(f"  {s['id']}: {s['count']}{' (carried)' if s['carried'] else ''}")
    print("jobTypes:", idx["jobTypeCounts"])
