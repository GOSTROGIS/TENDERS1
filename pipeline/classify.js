/* classify.js — browser mirror of pipeline/classify.py.
   TAGGING ONLY, never a gate (Gabriel, 2026-12-06: unfiltered ingestion).
   Adds jobTypes[] and indigenous flag to a row; rows matching nothing get
   ["other"]. Kept in parity with classify.py by tests/fixtures. The TAXONOMY
   block below is generated from taxonomy/taxonomy.json (the taxonomy of
   record) — regenerate it, never hand-edit it; tests/test_funnel_contract.py
   fails if it drifts. */
(function (g) {
  "use strict";
  var TAXONOMY = {
    "jobTypes": [
      {
        "id": "construction",
        "unspscSegments": [
          "72"
        ],
        "naicsPrefixes": [
          "23"
        ],
        "pscPrefixes": [
          "Y"
        ],
        "keywords": [
          "construction",
          "renovation",
          "retrofit",
          "demolition",
          "design-build",
          "general contracting",
          "roofing",
          "paving",
          "watermain",
          "excavation",
          "construction",
          "rénovation",
          "démolition",
          "excavation"
        ]
      },
      {
        "id": "consulting",
        "unspscSegments": [
          "80",
          "81"
        ],
        "naicsPrefixes": [
          "5416",
          "5413"
        ],
        "pscPrefixes": [
          "R"
        ],
        "keywords": [
          "consulting",
          "consultant",
          "advisory",
          "consultation",
          "services-conseils",
          "consultant"
        ]
      },
      {
        "id": "forestry",
        "unspscSegments": [
          "70"
        ],
        "unspscClasses": [
          "7015",
          "7016",
          "7017"
        ],
        "naicsPrefixes": [
          "113",
          "1153"
        ],
        "pscPrefixes": [
          "F"
        ],
        "keywords": [
          "forestry",
          "timber",
          "silviculture",
          "reforestation",
          "tree planting",
          "logging",
          "stumpage",
          "foresterie",
          "bois d'oeuvre",
          "sylviculture",
          "reboisement"
        ]
      },
      {
        "id": "marketing",
        "unspscClasses": [
          "8014",
          "8210"
        ],
        "naicsPrefixes": [
          "5418"
        ],
        "pscPrefixes": [
          "R7",
          "T"
        ],
        "keywords": [
          "marketing",
          "advertising",
          "communications",
          "public relations",
          "media buying",
          "branding",
          "publicité",
          "communications",
          "relations publiques"
        ]
      },
      {
        "id": "web-development",
        "unspscClasses": [
          "8111",
          "8116"
        ],
        "naicsPrefixes": [
          "541511",
          "541512",
          "518"
        ],
        "pscPrefixes": [
          "D"
        ],
        "keywords": [
          "web development",
          "website",
          "software development",
          "application development",
          "web design",
          "développement web",
          "site web",
          "logiciel"
        ]
      },
      {
        "id": "gis-data",
        "unspscClasses": [
          "8115",
          "8111"
        ],
        "naicsPrefixes": [
          "54137",
          "541370",
          "518",
          "541512"
        ],
        "pscPrefixes": [
          "T",
          "D"
        ],
        "keywords": [
          "gis",
          "geographic information",
          "geomatics",
          "mapping",
          "surveying",
          "survey",
          "geospatial",
          "data services",
          "remote sensing",
          "lidar",
          "géomatique",
          "cartographie",
          "arpentage",
          "données"
        ]
      },
      {
        "id": "construction-management",
        "unspscClasses": [
          "8110",
          "8016"
        ],
        "naicsPrefixes": [
          "236",
          "541330"
        ],
        "pscPrefixes": [
          "R",
          "C"
        ],
        "keywords": [
          "construction management",
          "project management",
          "construction inspection",
          "gestion de projet",
          "gestion de construction",
          "surveillance de chantier"
        ]
      },
      {
        "id": "subcontractor-trades",
        "unspscClasses": [
          "7212",
          "7215",
          "7315"
        ],
        "naicsPrefixes": [
          "238"
        ],
        "pscPrefixes": [
          "J",
          "Z"
        ],
        "keywords": [
          "electrical",
          "mechanical",
          "hvac",
          "plumbing",
          "welding",
          "millwright",
          "machinist",
          "électrique",
          "mécanique",
          "plomberie",
          "soudage"
        ]
      },
      {
        "id": "business-management",
        "unspscSegments": [
          "80",
          "84"
        ],
        "naicsPrefixes": [
          "5416",
          "561"
        ],
        "pscPrefixes": [
          "R"
        ],
        "keywords": [
          "management services",
          "business services",
          "administrative services",
          "facility management",
          "property management",
          "gestion",
          "services administratifs",
          "gestion immobilière"
        ]
      }
    ]
  };
  var INDIGENOUS = /procurement strategy for indigenous business|\bPSIB\b|indigenous business directory|set[- ]aside for indigenous|indigenous set[- ]aside|first nation|tribal council|inuit|métis|metis nation|on[- ]reserve|reserve lands|indigenous lands|entreprise autochtone|première nation/i;

  function classify(row) {
    var segText = ((row.commodities || []).join(" ") + " " + (row.unspsc || []).join(" "));
    var naics = (row.naics || []).concat((segText.match(/NAICS\s+(\d+)/g) || []).map(function (s) { return s.replace(/NAICS\s+/, ""); }));
    var psc = (row.psc || []).concat((segText.match(/PSC\s+([A-Z]\d*)/g) || []).map(function (s) { return s.replace(/PSC\s+/, ""); }));
    var text = [row.title, row.description, row.buyer].map(function (v) { return v == null ? "" : String(v); }).join(" ").toLowerCase();
    var tags = [];
    TAXONOMY.jobTypes.forEach(function (jt) {
      var hit = false;
      (jt.unspscSegments || []).forEach(function (s) { if (new RegExp("(?<!\\d)" + s + "\\d{4}").test(segText)) hit = true; });
      (jt.unspscClasses || []).forEach(function (s) { if (new RegExp("(?<!\\d)" + s + "\\d{2}").test(segText)) hit = true; });
      (jt.naicsPrefixes || []).forEach(function (p) { naics.forEach(function (n) { if (String(n).indexOf(p) === 0) hit = true; }); });
      (jt.pscPrefixes || []).forEach(function (p) { psc.forEach(function (x) { if (String(x).toUpperCase().indexOf(p) === 0) hit = true; }); });
      if (!hit) (jt.keywords || []).forEach(function (kw) { if (text.indexOf(kw) >= 0) hit = true; });
      if (hit) tags.push(jt.id);
    });
    var out = Object.assign({}, row);
    out.jobTypes = tags.length ? tags : ["other"];
    var hay = text + " " + (row.buyer || "").toLowerCase() + " " + (row.regions || []).join(" ").toLowerCase() + " " +
      (row.mentions || []).map(function (m) { return (m.quotes || []).join(" "); }).join(" ").toLowerCase();
    out.indigenous = INDIGENOUS.test(hay) || (row.mentions || []).some(function (m) { return m.key === "indigenous" || m.key === "set_aside"; });
    return out;
  }
  var api = { classify: classify, TAXONOMY: TAXONOMY };
  g.TENDERS1_CLASSIFY = api;
  if (typeof module === "object" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
