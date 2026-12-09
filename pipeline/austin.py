# -*- coding: utf-8 -*-
"""Austin Finance Online (AFO) Active Solicitations -> rows.

Public list: https://financeonline.austintexas.gov/afo/account_services/solicitation/solicitations.cfm
(HTTP 200, static HTML, verified 2026-12-06; robots.txt 404 on the host —
no disallow). Category pages take ?ccat=<id> (the census's ccat=110 page
held only 2 of the 22 active solicitations — always read the unfiltered
page). Each solicitation is a <div class="well parent"> block:
  <strong><a href="solicitation_details.cfm?sid=<id>">IFB 6100 CLMC1105</a></strong>
  Due Date: <strong>12/15/2026 at  2PM</strong>
  <strong><title></strong><br/><description>
Anchor text = solicitation type + department code + solicitation number.
Due time prints as e.g. "2PM" (Central, unstated) -> date + time text kept
in description; closes is date-only plus hour when unambiguous (2PM ->
14:00). Since 2026-12-09 (#45) a timed closes carries the Austin
(America/Chicago) UTC offset via _common.zoned_iso — the AFO page is the
City of Austin's own list and its due times are Austin local; a date-only
closes (no time printed) stays date-only.
"""
from __future__ import annotations
import re
from _common import row_base, text, zoned_iso

LIST_URL = "https://financeonline.austintexas.gov/afo/account_services/solicitation/solicitations.cfm"
DETAIL = "https://financeonline.austintexas.gov/afo/account_services/solicitation/solicitation_details.cfm?sid="

def _closes(due: str) -> str:
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(AM|PM)?", due or "", re.I)
    if not m:
        m2 = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", due or "")
        return f"{m2.group(3)}-{int(m2.group(1)):02d}-{int(m2.group(2)):02d}" if m2 else ""
    mo, d, y, hh, mm, ap = m.group(1), m.group(2), m.group(3), int(m.group(4)), m.group(5) or "00", (m.group(6) or "").upper()
    if ap == "PM" and hh < 12: hh += 12
    if ap == "AM" and hh == 12: hh = 0
    return f"{y}-{int(mo):02d}-{int(d):02d}T{hh:02d}:{mm}:00"

def parse_austin(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    for block in re.findall(r'<div class="well parent">(.*?)</div>\s*</div>', html_text or "", re.S | re.I):
        anchor = re.search(r'solicitation_details\.cfm\?sid=(\d+)"[^>]*>([^<]+)</a>', block)
        if not anchor:
            continue
        sid, label = anchor.group(1), text(anchor.group(2))
        if sid in seen:
            continue
        seen.add(sid)
        parts = label.split()
        stype = parts[0] if parts else ""
        number = parts[-1] if len(parts) > 1 else label
        due = re.search(r"Due Date:\s*<strong>([^<]+)</strong>", block)
        rest = block[anchor.end():]
        rest = re.sub(r"Due Date:.*?</div>", "", rest, flags=re.S | re.I)
        title_m = re.search(r"<strong>([^<]+)</strong>", rest)
        title = text(title_m.group(1)) if title_m else ""
        desc = text(rest[title_m.end():]) if title_m else text(rest)
        closes = _closes(text(due.group(1))) if due else ""
        if "T" in closes:  # a timed close is Austin local; a date-only one stays date-only
            closes = zoned_iso(closes, "America/Chicago")
        tenders.append(row_base(
            id="austin-afo:" + number, source="austin-afo",
            title=title, reference=number, solicitation=number,
            buyer="City of Austin",
            buyerRegion="Texas", regions=["Texas"], stateCode="TX",
            noticeType=stype, method=stype,
            opportunityRegions=["Texas"],
            published="",
            closes=closes,
            url=DETAIL + sid,
            description=(desc[:600] + (f" Due: {text(due.group(1))}." if due else ""))))
    return tenders
