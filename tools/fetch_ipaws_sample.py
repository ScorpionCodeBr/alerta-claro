#!/usr/bin/env python3
"""Regenerate the D3 calibration sample from the public OpenFEMA API.

Dataset: FEMA IPAWS Archived Alerts (OpenFEMA API v1; catalogued at
https://catalog.data.gov/dataset/ipaws-archived-alerts). Query: every
record with sent in [2024-05-06T00:00:00Z, 2024-05-13T00:00:00Z),
status = Actual, msgType = Alert, ordered by sent ascending,
$top=1000. Extraction (test/demo events excluded, CAP fields mapped)
lives in alerta_claro.calibration so the study and the tool share one
implementation. Output: examples/ipaws-2024-05-06.json

Usage: python3 tools/fetch_ipaws_sample.py [output.json]
"""

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from alerta_claro.calibration import extract_sample  # noqa: E402

API = "https://www.fema.gov/api/open/v1/IpawsArchivedAlerts"
FILTER = ("sent ge '2024-05-06T00:00:00.000Z' and "
          "sent lt '2024-05-13T00:00:00.000Z' and "
          "status eq 'Actual' and msgType eq 'Alert'")
RETRIEVED = "2027-01-01"


def main() -> int:
    query = urllib.parse.urlencode({
        "$top": "1000", "$orderby": "sent asc", "$filter": FILTER})
    url = f"{API}?{query}"
    with urllib.request.urlopen(url, timeout=120) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    entries = extract_sample(payload)
    sample = {
        "dataset": "FEMA IPAWS Archived Alerts (OpenFEMA API v1)",
        "dataset_url": "https://catalog.data.gov/dataset/ipaws-archived-alerts",
        "api_url": API,
        "query_filter": FILTER,
        "retrieved": RETRIEVED,
        "note": ("Real historical CAP v1.2 alerts (United States, IPAWS). "
                 "Test and demo events excluded. Entries keep the CAP "
                 "identifier, sent timestamp, event name and the mapped "
                 "linter fields only; sender e-mail addresses from the "
                 "raw CAP are NOT stored."),
        "synthetic": False,
        "entries": entries,
    }
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else (
        ROOT / "examples" / "ipaws-2024-05-06.json")
    out.write_text(json.dumps(sample, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(f"wrote {out} with {len(entries)} entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
