# -*- coding: utf-8 -*-
"""The TENDERS1 <-> SlipCurve funnel contract — the maintenance check.

SlipCurve's board and GIS Tender Map read this repo's published list
through engine/mc-tenders.js's loadTenders1. If the published format
drifts from what that reader verifies, the board silently falls back
to its frozen legacy snapshot — the failure this check exists to make
loud instead. Run after every republication:

    python3 -m unittest tests.test_funnel_contract -v
    (or: python3 tests/test_funnel_contract.py)

It pins, against the data actually published in data/:
  1. the index shape {generated, total, sources, jobTypeCounts, parts}
     with every part carrying {path, bytes, sha256, count};
  2. every part file present, byte- and sha256-exact against the index,
     its row count equal to the index's count, the counts totalling
     the index's total;
  3. every row carrying jobTypes (a non-empty list of taxonomy ids)
     and an indigenous boolean; per-source row counts equal to the
     index's source counts; jobTypeCounts recomputed from the rows
     equal to the index's;
  4. pipeline/classify.js's TAXONOMY block identical to
     taxonomy/taxonomy.json (it is generated from it — drift here is
     what the 2026-12-06 fix repaired);
  5. pipeline/classify.py and pipeline/classify.js agreeing on a
     fixture set (skipped when Node is absent);
  6. SlipCurve's own reader consuming the published list whole, when
     a SlipCurve checkout is available (SLIPCURVE_ENGINE env var, or
     the known workspace clone) — skipped with a note otherwise; the
     reader is also pinned from the SlipCurve side by
     tools/test_tenders.py's Tenders1Funnel class.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TAXONOMY = json.loads((ROOT / "taxonomy" / "taxonomy.json").read_text(encoding="utf-8"))
TAXONOMY_IDS = [jt["id"] for jt in TAXONOMY["jobTypes"]]

sys.path.insert(0, str(ROOT / "pipeline"))
from classify import classify as py_classify  # noqa: E402


def _index():
    return json.loads((DATA / "index.json").read_text(encoding="utf-8"))


def _parts(index):
    out = []
    for entry in index["parts"]:
        raw = (DATA / entry["path"]).read_bytes()
        out.append((entry, raw, json.loads(raw.decode("utf-8"))["tenders"]))
    return out


class IndexAndParts(unittest.TestCase):
    def test_index_shape(self):
        index = _index()
        for key in ("generated", "total", "sources", "jobTypeCounts", "parts"):
            self.assertIn(key, index)
        self.assertIsInstance(index["total"], int)
        for entry in index["parts"]:
            for key in ("path", "bytes", "sha256", "count"):
                self.assertIn(key, entry, "a part entry is missing " + key)
        for entry in index["sources"]:
            for key in ("id", "count"):
                self.assertIn(key, entry, "a source entry is missing " + key)

    def test_parts_verify_against_the_index(self):
        index = _index()
        total = 0
        for entry, raw, rows in _parts(index):
            self.assertEqual(len(raw), entry["bytes"], entry["path"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), entry["sha256"],
                             entry["path"] + ": sha256 disagrees with the index")
            self.assertEqual(len(rows), entry["count"], entry["path"])
            total += len(rows)
        self.assertEqual(total, index["total"],
                         "the parts do not total the index's total")

    def test_every_row_is_tagged_and_the_counts_are_the_rows(self):
        index = _index()
        by_source, by_type = {}, {}
        for _entry, _raw, rows in _parts(index):
            for row in rows:
                self.assertIsInstance(row.get("jobTypes"), list)
                self.assertTrue(row["jobTypes"], "jobTypes is never empty")
                for tag in row["jobTypes"]:
                    self.assertIn(tag, TAXONOMY_IDS)
                self.assertIsInstance(row.get("indigenous"), bool)
                by_source[row["source"]] = by_source.get(row["source"], 0) + 1
                for tag in row["jobTypes"]:
                    by_type[tag] = by_type.get(tag, 0) + 1
        # Zero-count sources are truthful index entries (a source whose
        # fetched rows all closed before the build — e.g. odf/usfs in
        # Dec 2026) and by definition contribute no rows; every source
        # claiming rows must match the rows exactly.
        self.assertEqual(by_source,
                         {s["id"]: s["count"] for s in index["sources"] if s["count"]})
        self.assertEqual(by_type, index["jobTypeCounts"])


class ClassifierDrift(unittest.TestCase):
    def test_classify_js_taxonomy_is_taxonomy_json(self):
        js = (ROOT / "pipeline" / "classify.js").read_text(encoding="utf-8")
        m = re.search(r"var TAXONOMY = (\{.*?\n  \});", js, re.S)
        self.assertIsNotNone(m, "classify.js carries no TAXONOMY block")
        embedded = json.loads(m.group(1))
        expected = []
        for jt in TAXONOMY["jobTypes"]:
            if jt["id"] == "other":
                continue
            entry = {"id": jt["id"]}
            for key in ("unspscSegments", "unspscClasses", "naicsPrefixes",
                        "pscPrefixes", "keywords"):
                if jt.get(key):
                    entry[key] = jt[key]
            expected.append(entry)
        self.assertEqual(embedded["jobTypes"], expected,
                         "classify.js's TAXONOMY has drifted from "
                         "taxonomy/taxonomy.json — regenerate it")

    @unittest.skipUnless(shutil.which("node"), "Node is not installed")
    def test_classify_py_and_js_agree(self):
        rows = [
            {"title": "Watermain construction and paving", "buyer": "City of Example",
             "description": "", "commodities": [], "unspsc": []},
            {"title": "Services de consultation en gestion", "buyer": "Ville d'Exemple",
             "description": "", "commodities": [], "unspsc": []},
            {"title": "Bois d'oeuvre — vente publique", "buyer": "MRNF",
             "description": "", "commodities": [], "unspsc": []},
            {"title": "Janitorial services", "buyer": "City of Example",
             "description": "Set aside under the Procurement Strategy for "
                            "Indigenous Business (PSIB).",
             "commodities": [], "unspsc": []},
            {"title": "Supply of office paper", "buyer": "City of Example",
             "description": "", "commodities": [], "unspsc": []},
        ]
        script = ("const C=require(process.argv[1]);const rows=JSON.parse(process.argv[2]);"
                  "process.stdout.write(JSON.stringify(rows.map(r=>C.classify(r))));")
        out = subprocess.run(
            ["node", "-e", script, str(ROOT / "pipeline" / "classify.js"),
             json.dumps(rows)], check=True, capture_output=True, text=True).stdout
        js = [(r["jobTypes"], r["indigenous"]) for r in json.loads(out)]
        py = [(r["jobTypes"], r["indigenous"]) for r in (py_classify(dict(r)) for r in rows)]
        self.assertEqual(py, js)


class SlipCurveReader(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node is not installed")
    def test_slipcurves_reader_consumes_the_published_list(self):
        engine = os.environ.get("SLIPCURVE_ENGINE") or str(
            Path.home() / "workspace" / "tenders-expansion" / "slipcurve-apply"
            / "repo" / "engine" / "mc-tenders.js")
        if not Path(engine).exists():
            self.skipTest("no SlipCurve checkout at " + engine +
                          " (set SLIPCURVE_ENGINE); the reader is pinned "
                          "from the SlipCurve side by Tenders1Funnel")
        index = _index()
        script = """
const fs=require('fs');
const T=require(process.argv[1]);
const dataDir=process.argv[2];
function fetchText(url){
  const path=url.endsWith('index.json') ? dataDir+'/index.json'
    : dataDir+'/'+url.split('/data/')[1];
  return Promise.resolve(fs.readFileSync(path,'utf8'));
}
const legacy={generated:'',sources:[],topics:[],linkOnly:[],tenders:[]};
T.loadTenders1(fetchText, legacy).then(out=>{
  const counts={};
  out.tenders.forEach(r=>{counts[r.source]=(counts[r.source]||0)+1;});
  process.stdout.write(JSON.stringify({total:out.tenders.length, counts:counts,
    funnel:out.funnel||null}));
}).catch(e=>{process.stdout.write(JSON.stringify({error:String(e&&e.message||e)}));});
"""
        proc = subprocess.run(["node", "-e", script, engine, str(DATA)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertNotIn("error", result,
                         "SlipCurve's reader refused the published list: "
                         + str(result.get("error")))
        self.assertEqual(result["total"], index["total"])
        self.assertEqual(result["counts"],
                         {s["id"]: s["count"] for s in index["sources"] if s["count"]})
        self.assertEqual(result["funnel"], "tenders1")


if __name__ == "__main__":
    unittest.main()
