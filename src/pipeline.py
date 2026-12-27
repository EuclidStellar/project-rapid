#!/usr/bin/env python3
"""
Project Rapid: datasheet PDFs -> Excel catalogue.

Design rule: no LLM or AI model calls anywhere in this pipeline.
Extraction is deterministic and geometry based. The datasheets use a
three column spec table (Spec type | Attribute | Value), so words are
bucketed by x position and grouped by y position. Every extracted value
keeps its source datasheet and page number.

First principles behind the schema:
1. A catalogue exists so an agent can filter and compare exactly.
   Fields customers filter on are typed numbers, not prose.
2. A value without provenance is a claim. Every value carries source.
3. Numbers that are not comparable must not look comparable.
   Base vs Super mode, TOPS vs FP4 TFLOPS, device temp vs module temp
   are separate columns.
4. Missing is not zero and not "No". Blank means the datasheet did
   not state it. The agent must say so instead of guessing.
"""
from __future__ import annotations

import argparse
import os
import re
import time
from concurrent.futures import ProcessPoolExecutor
import sys
from collections import defaultdict
from pathlib import Path

import pymupdf
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# Column x boundaries observed in the datasheet table layout.
SPEC_X_MAX = 140
ATTR_X_MAX = 330

HEADER_FILL = PatternFill("solid", fgColor="0B3D2E")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=10)
TITLE_FONT = Font(bold=True, size=13, color="0B3D2E")


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_product(pdf_path: Path) -> dict:
    """Extract title, summary and spec rows with page provenance."""
    doc = pymupdf.open(pdf_path)
    title = ""
    summary_lines: list[str] = []
    specs: list[dict] = []

    for page_no, page in enumerate(doc, start=1):
        words = page.get_text("words")  # x0, y0, x1, y1, text, ...
        # Group words into visual lines by rounded y.
        lines: dict[int, list] = defaultdict(list)
        for w in words:
            lines[round(w[1] / 4)].append(w)

        in_table = False
        current: dict | None = None
        for key in sorted(lines):
            row = sorted(lines[key], key=lambda w: w[0])
            text = clean(" ".join(w[4] for w in row))
            if not text or re.fullmatch(r"Page \d+", text):
                continue
            if text == "Specifications":
                in_table = True
                continue
            if text == "Spec type Attribute Value":
                in_table = True
                continue
            if not in_table:
                # Title is the largest text on page 1; summary follows it.
                if page_no == 1:
                    if not title:
                        title = text
                    else:
                        summary_lines.append(text)
                continue

            spec = clean(" ".join(w[4] for w in row if w[0] < SPEC_X_MAX))
            attr = clean(" ".join(w[4] for w in row if SPEC_X_MAX <= w[0] < ATTR_X_MAX))
            value = clean(" ".join(w[4] for w in row if w[0] >= ATTR_X_MAX))

            if spec and attr:
                current = {
                    "spec_type": spec,
                    "attribute": attr,
                    "value": value,
                    "source_file": pdf_path.name,
                    "source_page": page_no,
                }
                specs.append(current)
            elif current is not None:
                # Continuation line: wrapped attribute or wrapped value.
                if attr:
                    current["attribute"] = clean(current["attribute"] + " " + attr)
                if value:
                    current["value"] = clean(current["value"] + " " + value)

    return {
        "product": title,
        "summary": clean(" ".join(summary_lines)),
        "source_file": pdf_path.name,
        "specs": specs,
    }


def num(value: str | None) -> float | None:
    if not value:
        return None
    m = re.search(r"-?[\d,]+(?:\.\d+)?", value.replace(",", ""))
    return float(m.group()) if m else None


def int_or_none(value: str | None) -> int | None:
    n = num(value)
    return int(n) if n is not None else None


def range_pair(value: str | None) -> tuple[float | None, float | None]:
    if not value:
        return None, None
    parts = re.findall(r"-?[\d.]+", value.replace(",", ""))
    if len(parts) >= 2:
        return float(parts[0]), float(parts[1])
    if len(parts) == 1:
        return None, float(parts[0])
    return None, None


# Curated catalogue columns: (column name, attribute name or special key, kind)
# kind: text | num | int | range_min | range_max
COLUMNS: list[tuple[str, str, str]] = [
    ("Product", "__product__", "text"),
    ("Manufacturer", "Manufacturer", "text"),
    ("Device Type", "Device Type", "text"),
    ("Product Line", "Product Line", "text"),
    ("Lifecycle Status", "Lifecycle Status", "text"),
    ("Platform", "Compute Platforms", "text"),
    ("Module Family", "Compute Module Families", "text"),
    ("Compute Module", "Compute Modules", "text"),
    ("AI Performance TOPS (base)", "Max AI Performance (TOPS)", "num"),
    ("AI Performance TOPS (Super mode)", "Max AI Performance, Super mode (TOPS)", "num"),
    ("AI Performance Basis", "AI Performance Basis", "text"),
    ("FP4 AI TFLOPS", "Max FP4 AI Performance (TFLOPS)", "num"),
    ("FP32 TFLOPS (base)", "Max FP32 TFLOPS", "num"),
    ("FP32 TFLOPS (Super mode)", "Max FP32 TFLOPS, Super mode", "num"),
    ("Memory GB", "Memory", "num"),
    ("Memory Type", "Memory Type", "text"),
    ("Memory Bandwidth GB/s (base)", "Memory Bandwidth (GB/s)", "num"),
    ("Memory Bandwidth GB/s (Super mode)", "Memory Bandwidth, Super mode (GB/s)", "num"),
    ("CPU Cores", "CPU Cores", "int"),
    ("GPU CUDA Cores", "GPU CUDA Cores", "int"),
    ("Tensor Cores", "Tensor Cores", "int"),
    ("NVDLA Engines", "NVDLA Engines", "int"),
    ("GPU Architecture", "GPU Architecture", "text"),
    ("Power Envelope Min W", "Power Envelope", "range_min"),
    ("Power Envelope Max W", "Power Envelope", "range_max"),
    ("Power Envelope Max W (Super mode)", "Power Envelope, Super mode", "range_max"),
    ("Power Input", "Power Input", "text"),
    ("Max Power Consumption W", "Max Power Consumption", "num"),
    ("Onboard Storage GB", "Onboard Storage", "num"),
    ("Ethernet Ports", "Ethernet Ports", "int"),
    ("Max Ethernet Speed", "Max Ethernet Speed", "text"),
    ("PoE Ports", "PoE Port Count", "int"),
    ("PoE Standard", "PoE Standard", "text"),
    ("USB Ports", "USB Ports", "int"),
    ("CAN Ports", "CAN Port Count", "int"),
    ("MIPI Camera Inputs", "MIPI Camera Inputs", "int"),
    ("GMSL Camera Inputs", "GMSL Camera Inputs", "int"),
    ("Serial Ports", "Serial Port Count", "int"),
    ("Digital I/O Channels", "Digital I/O Channels (Total)", "int"),
    ("M.2 Slots", "M.2 Slot Count", "int"),
    ("M.2 Keys", "M.2 Slots (Key / Size)", "text"),
    ("HDMI", "HDMI", "text"),
    ("DisplayPort", "DisplayPort", "text"),
    ("WiFi/Bluetooth", "WiFi/Bluetooth", "text"),
    ("Cellular", "Cellular", "text"),
    ("Cooling", "Cooling", "text"),
    ("Min Operating Temp C (device)", "Min Operating Temp (device)", "num"),
    ("Max Operating Temp C (device)", "Max Operating Temp (device)", "num"),
    ("Operating Temp Condition", "Operating Temp Condition", "text"),
    ("Module Max TTP Temp C", "Module Max TTP Temperature", "num"),
    ("Module Max Junction Temp C", "Module Max Junction Temperature", "num"),
    ("IP Rating", "IP Rating", "text"),
    ("Dimensions mm", "Dimensions", "text"),
    ("Weight g", "Weight", "num"),
    ("Form Factor", "Form Factor", "text"),
    ("Mounting", "Mounting Type", "text"),
    ("Certifications", "Certifications", "text"),
    ("SDK Support", "SDK Support", "text"),
    ("PoE (stated)", "PoE", "text"),
    ("CAN Bus (stated)", "CAN Bus", "text"),
    ("PCIe Max Generation", "PCIe Max Generation", "int"),
    ("SFP/QSFP Ports", "SFP/QSFP Ports", "int"),
    ("Application Domains", "Application Domains", "text"),
    ("Shock Rating", "Shock Rating", "text"),
    ("Vibration Rating", "Vibration Rating", "text"),
    ("Humidity Rating", "Humidity Rating", "text"),
    ("Summary (from datasheet)", "__summary__", "text"),
    ("Source Datasheet", "__source__", "text"),
]

FIELD_GUIDE = [
    ("Product / Manufacturer / Device Type / Lifecycle",
     "Identity first. A module, a dev kit and a finished system are not interchangeable, and EOL status changes whether sales should quote it at all. Blank lifecycle means unstated, not active."),
    ("AI Performance TOPS base vs Super mode",
     "Separate columns because Super mode numbers need a power mode change. Mixing them makes a smaller product look faster than it is out of the box."),
    ("AI Performance Basis + FP4 TFLOPS",
     "TOPS and FP4 TFLOPS are different precisions. Thor parts headline FP4, Orin parts headline INT8 TOPS. The basis column stops the agent ranking them as if they were the same unit."),
    ("Memory GB / Type / Bandwidth",
     "The three fields that decide whether a model fits and how fast tokens move. Bandwidth is split base vs Super for the same reason as TOPS."),
    ("CPU / CUDA / Tensor / NVDLA / Architecture",
     "Compute shape, for customers who know their workload is CUDA, DLA or CPU bound. Architecture signals software generation (Maxwell to Blackwell)."),
    ("Power Envelope Min/Max + Super Max",
     "Typed numbers so the agent can filter by a power budget. Envelope is what the module can draw, not what a finished system consumes, so Max Power Consumption is kept apart."),
    ("I/O counts (Ethernet, PoE, USB, CAN, MIPI, GMSL, Serial, DIO, M.2)",
     "Counts, not yes/no, because real questions are 'at least 2 PoE cameras' or '4 GMSL inputs'. Presence flags like HDMI stay text."),
    ("Cooling + device temp range + condition",
     "Industrial buyers filter on temperature. The condition column matters: several ratings depend on power mode or airflow, and quoting the number without it is how wrong answers happen."),
    ("Module TTP / Junction temp",
     "Kept separate from device operating temp. A module TTP of 80 C is not a promise the finished box runs at 80 C ambient."),
    ("IP Rating / Dimensions / Weight / Mounting / Certifications",
     "Deployment fit: outdoor, DIN rail, railway, medical. Certifications are often the real gate, not performance."),
    ("Summary (from datasheet)",
     "The manufacturer's own one-liner, kept verbatim with source, so the agent has context the typed fields cannot carry. It is context, never a substitute for a typed value."),
    ("Blank cells",
     "Blank means the datasheet did not state it. It never means zero, No, or not supported. The agent is instructed to say 'not in the catalogue' for blanks."),
]


def build_row(product: dict) -> tuple[dict, list[dict]]:
    by_attr: dict[str, dict] = {}
    warnings = []
    for spec in product["specs"]:
        key = spec["attribute"]
        if key in by_attr and by_attr[key]["value"] != spec["value"]:
            warnings.append({
                "product": product["product"], "field": key,
                "issue": f"Conflicting values: {by_attr[key]['value']!r} vs {spec['value']!r}",
            })
        by_attr.setdefault(key, spec)

    row: dict[str, object] = {}
    for col, attr, kind in COLUMNS:
        if attr == "__product__":
            row[col] = product["product"]
        elif attr == "__summary__":
            row[col] = product["summary"]
        elif attr == "__source__":
            row[col] = product["source_file"]
        else:
            raw = by_attr.get(attr, {}).get("value")
            if kind == "text":
                row[col] = raw
            elif kind == "num":
                row[col] = num(raw)
            elif kind == "int":
                row[col] = int_or_none(raw)
            elif kind == "range_min":
                row[col] = range_pair(raw)[0]
            elif kind == "range_max":
                row[col] = range_pair(raw)[1]
    return row, warnings


def style_sheet(ws, widths: list[int], freeze: str = "A2") -> None:
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 34
    ws.freeze_panes = freeze
    ws.auto_filter.ref = ws.dimensions
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="data/datasheets", help="Folder of datasheet PDFs")
    ap.add_argument("--output", default="output/nvidia_marketplace_catalogue.xlsx")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1),
                    help="Parallel extraction workers (default: up to 8)")
    args = ap.parse_args()

    pdfs = sorted(Path(args.input).rglob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found under {args.input}", file=sys.stderr)
        return 1

    started = time.perf_counter()
    if args.workers > 1 and len(pdfs) > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            products = list(pool.map(extract_product, pdfs))
    else:
        products = [extract_product(p) for p in pdfs]
    extract_s = time.perf_counter() - started
    rows, all_warnings = [], []
    for product in products:
        row, warnings = build_row(product)
        rows.append(row)
        all_warnings.extend(warnings)

    wb = Workbook()

    # Sheet 1: Catalogue, one row per product.
    ws = wb.active
    ws.title = "Catalogue"
    headers = [c[0] for c in COLUMNS]
    ws.append(headers)
    for row in rows:
        ws.append([row[h] for h in headers])
    style_sheet(ws, [30] + [16] * (len(headers) - 2) + [44, 34], freeze="B2")
    for r in ws.iter_rows(min_row=2):
        r[0].font = Font(bold=True)
        r[-2].alignment = Alignment(wrap_text=True, vertical="top")
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1

    # Sheet 2: Sources, every extracted value with provenance.
    ws2 = wb.create_sheet("Sources")
    ws2.append(["Product", "Spec Type", "Attribute", "Raw Value", "Source Datasheet", "Source Page"])
    for product in products:
        for spec in product["specs"]:
            ws2.append([product["product"], spec["spec_type"], spec["attribute"],
                        spec["value"], spec["source_file"], spec["source_page"]])
    style_sheet(ws2, [32, 16, 42, 52, 48, 13])

    # Sheet 3: Field guide, why each field exists.
    ws3 = wb.create_sheet("Field Guide")
    ws3.append(["Field group", "Why it is in the catalogue"])
    for group, why in FIELD_GUIDE:
        ws3.append([group, why])
    style_sheet(ws3, [44, 120])
    for r in ws3.iter_rows(min_row=2):
        r[0].font = Font(bold=True)
        r[1].alignment = Alignment(wrap_text=True, vertical="top")
        ws3.row_dimensions[r[0].row].height = 42

    # Sheet 4: Coverage and QA.
    ws4 = wb.create_sheet("Coverage QA")
    ws4.append(["Product", "Spec rows extracted", "Catalogue fields filled",
                "Catalogue fields blank (not stated)", "Source Datasheet"])
    for product, row in zip(products, rows):
        filled = sum(1 for h in headers if row[h] not in (None, ""))
        ws4.append([product["product"], len(product["specs"]), filled,
                    len(headers) - filled, product["source_file"]])
    ws4.append([])
    ws4.append(["Extraction warnings", len(all_warnings)])
    for w in all_warnings:
        ws4.append([w["product"], w["field"], w["issue"]])
    ws4.append([])
    ws4.append(["Known traps the agent must respect"])
    for note in [
        "TOPS (INT8) and FP4 TFLOPS are different precisions. Never rank Thor FP4 against Orin TOPS as one number.",
        "Super mode values need a power mode change. Always state base and Super separately.",
        "Blank lifecycle does not mean Active. TX2, NRU-120S and reComputer J2012 are stated EOL.",
        "Device operating temp and module TTP/junction temp are different measurements.",
        "Jetson Nano and TX2 datasheets state no TOPS value. Do not invent one from FP32.",
        "Price, lead time, stock and warranty appear in no datasheet. The agent must refuse and route to sales.",
    ]:
        ws4.append([note])
    style_sheet(ws4, [36, 20, 22, 30, 48])

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)

    total_specs = sum(len(p["specs"]) for p in products)
    print(f"Products: {len(products)}  Spec rows extracted: {total_specs}  Warnings: {len(all_warnings)}")
    print(f"Extraction: {extract_s:.2f}s for {len(pdfs)} PDFs "
          f"({len(pdfs) / max(extract_s, 1e-9):.0f} PDFs/s, {args.workers} workers)")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
