# -*- coding: utf-8 -*-
"""TENDERS1 local refresh — runs on this VM, no GitHub Actions.

    python3 pipeline/refresh.py WORK_DIR

Fetches every source this pipeline can read server-side, writes one JSON
file per source into WORK_DIR/inputs/, then builds the published list into
WORK_DIR/repo-data/ via build_list.py. Sources the pipeline cannot read
server-side (relay/browser sources: BC Bid, bids&tenders, Bonfire, OpenGov,
provincial portals) are carried forward from the last verified published
snapshot, marked "carried": true — the same carry pattern the old hourly
job used for BC Bid and SAM. SAM.gov stays button-only by Gabriel's ruling
(2026-12-03) and is never in the automatic list.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bmmb import BMMB_LIST, parse_bmmb  # noqa: E402
from build_list import build  # noqa: E402
from canadabuys import CANADABUYS_CSV, parse_canadabuys_all  # noqa: E402
from nbon import fetch_nbon  # noqa: E402
from usa_forestry_tribal import FETCHERS as USA_FETCHERS  # noqa: E402
from usa_state_portals2 import FETCHERS as USA2_FETCHERS  # noqa: E402
from usa_state_portals1 import FETCHERS as USA1_FETCHERS  # noqa: E402
from usa_cities_dot import FETCHERS as USA4_FETCHERS  # noqa: E402

UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 local refresh)"}


def _get(url: str, timeout: int = 180) -> str:
    # One retry on transport-level failures: a truncated read
    # (http.client.IncompleteRead from the BMMB host) crashed the
    # 2026-12-06 refresh #7 run before any other source was fetched.
    import http.client
    last = None
    for _attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8-sig", errors="replace")
        except (http.client.IncompleteRead, ConnectionError, TimeoutError) as e:
            last = e
    raise last


def main() -> int:
    work = Path(sys.argv[1])
    inputs = work / "inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    cb_rows = parse_canadabuys_all(_get(CANADABUYS_CSV))
    (inputs / "canadabuys.json").write_text(json.dumps(
        {"source": "canadabuys", "fetchedAt": now, "rows": cb_rows}, ensure_ascii=False), encoding="utf-8")
    print(f"canadabuys: {len(cb_rows)} open rows (unfiltered)")

    bmmb_rows = parse_bmmb(_get(BMMB_LIST, timeout=60))
    (inputs / "bmmb.json").write_text(json.dumps(
        {"source": "bmmb", "fetchedAt": now, "rows": bmmb_rows}, ensure_ascii=False), encoding="utf-8")
    print(f"bmmb: {len(bmmb_rows)} timber sales")

    # NBON reads only from this VM (its production failure was a
    # GitHub-runner fetch failure; measured working locally 2026-12-06,
    # 96 rows against the portal answer's own 96). A failed read is
    # reported and the source is absent from this build — never carried,
    # never guessed — and the checkpoint records it.
    try:
        nbon_rows, nbon_info = fetch_nbon()
        (inputs / "nbon.json").write_text(json.dumps(
            {"source": "nbon", "fetchedAt": now, "rows": nbon_rows}, ensure_ascii=False), encoding="utf-8")
        print(f"nbon: {len(nbon_rows)} open rows (portal answer carried {nbon_info['listed']}; "
              f"capped={nbon_info['capped']})")
    except Exception as exc:  # noqa: BLE001 - reported, source absent, build continues
        print(f"nbon: FAILED ({exc}); source absent from this build")

    # USA cluster-3 (tribal + forestry): each fetcher is independent; a
    # failed read is reported and that source is absent from this build.
    for source, fetch in sorted({**USA_FETCHERS, **USA2_FETCHERS, **USA1_FETCHERS, **USA4_FETCHERS}.items()):
        try:
            rows, note = fetch()
            (inputs / f"{source}.json").write_text(json.dumps(
                {"source": source, "fetchedAt": now, "rows": rows}, ensure_ascii=False), encoding="utf-8")
            print(f"{source}: {len(rows)} rows ({note})")
        except Exception as exc:  # noqa: BLE001 - reported, source absent, build continues
            print(f"{source}: FAILED ({exc}); source absent from this build")

    legacy_path = work / "legacy-snapshot.json"
    if legacy_path.exists():
        legacy = json.loads(legacy_path.read_text(encoding="utf-8"))
        carried: dict[str, list] = {}
        for row in legacy.get("tenders", []):
            if row.get("source") in ("canadabuys", "sam"):
                continue  # canadabuys is fresh above; sam is button-only
            carried.setdefault(row["source"], []).append(row)
        for source, rows in sorted(carried.items()):
            (inputs / f"carried-{source}.json").write_text(json.dumps(
                {"source": source, "fetchedAt": legacy.get("generated", ""), "carried": True, "rows": rows},
                ensure_ascii=False), encoding="utf-8")
            print(f"carried {source}: {len(rows)} rows from snapshot {legacy.get('generated')}")

    index = build(inputs, work / "repo-data")
    print(f"TOTAL {index['total']} rows in {len(index['parts'])} parts")
    print("jobTypes:", index["jobTypeCounts"])

    # Every republication regenerates SlipCurve's fallback snapshot
    # from THIS build output (pipeline/fallback_snapshot.py), so the
    # board's fallback can never again freeze behind the funnel list.
    # Failure-isolated like the geo stage: a fallback failure is
    # reported loudly here and the republication itself still stands —
    # the funnel list above is already built and valid. Set
    # TENDERS1_SKIP_FALLBACK=1 to skip (e.g. an offline rebuild).
    if os.environ.get("TENDERS1_SKIP_FALLBACK"):
        print("fallback snapshot: skipped (TENDERS1_SKIP_FALLBACK set)")
    else:
        try:
            from fallback_snapshot import regenerate
            result = regenerate(work / "repo-data")
            print(f"fallback snapshot: regenerated from this build "
                  f"({result['rows']} rows, placed={result['placed']}, "
                  f"polygons={result['polygons']}), SLIPCURVE commit "
                  f"{result['commit']}")
        except Exception as exc:  # noqa: BLE001 - reported, never fatal
            print(f"fallback snapshot: FAILED ({type(exc).__name__}: {exc}); "
                  "the republication stands, the previous fallback stays "
                  "published — rerun pipeline/fallback_snapshot.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
