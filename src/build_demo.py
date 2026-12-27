#!/usr/bin/env python3
"""Export the Excel catalogue to JSON for the static working demo."""
import json
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
wb = load_workbook(ROOT / "output" / "nvidia_marketplace_catalogue.xlsx", data_only=True)

ws = wb["Catalogue"]
headers = [c.value for c in ws[1]]
products = [dict(zip(headers, row)) for row in ws.iter_rows(min_row=2, values_only=True)]

ws = wb["Sources"]
headers = [c.value for c in ws[1]]
sources = [dict(zip(headers, row)) for row in ws.iter_rows(min_row=2, values_only=True)]

out = ROOT / "demo_data.json"
out.write_text(json.dumps({"products": products, "sources": sources}, default=str))
print(f"Wrote {out.name}: {len(products)} products, {len(sources)} sourced values")
