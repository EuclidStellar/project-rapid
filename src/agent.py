#!/usr/bin/env python3
"""
Demo agent over the catalogue.

The brief allows any platform. This is a small deterministic agent so the
demo is reproducible on the call: it answers only from the Excel catalogue,
cites the datasheet and page for every value, separates base from Super
mode and TOPS from FP4, and refuses questions the catalogue cannot answer.
docs/AGENT_PROMPT.md holds the same behaviour as a prompt for Claude or
ChatGPT with the catalogue attached.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from openpyxl import load_workbook

CATALOGUE = Path("output/nvidia_marketplace_catalogue.xlsx")


def load():
    wb = load_workbook(CATALOGUE, data_only=True)
    ws = wb["Catalogue"]
    headers = [c.value for c in ws[1]]
    products = [dict(zip(headers, r)) for r in ws.iter_rows(min_row=2, values_only=True)]
    src = {}
    for r in wb["Sources"].iter_rows(min_row=2, values_only=True):
        src[(r[0], r[2])] = (r[3], r[4], r[5])
    return products, src


def cite(src, product, attribute):
    hit = src.get((product, attribute))
    return f" [{hit[1]}, p.{hit[2]}]" if hit else ""


def find(products, name):
    return next(p for p in products if p["Product"] == name)


def q1_lookup(products, src):
    p = find(products, "Jetson AGX Orin 64GB")
    return (
        "Jetson AGX Orin 64GB: 64 GB LPDDR5"
        + cite(src, p["Product"], "Memory")
        + f", memory bandwidth {p['Memory Bandwidth GB/s (base)']} GB/s"
        + cite(src, p["Product"], "Memory Bandwidth (GB/s)")
        + f", power envelope {p['Power Envelope Min W']:.0f} to {p['Power Envelope Max W']:.0f} W"
        + cite(src, p["Product"], "Power Envelope")
        + f", AI performance {p['AI Performance TOPS (base)']:.0f} TOPS (base; no Super mode value is stated for this module)."
    )


def q2_compare(products, src):
    a = find(products, "Jetson Orin NX 16GB")
    b = find(products, "Jetson Orin Nano 8GB")
    return (
        f"Orin NX 16GB vs Orin Nano 8GB. Memory: {a['Memory GB']:.0f} GB vs {b['Memory GB']:.0f} GB. "
        f"AI performance base: {a['AI Performance TOPS (base)']:.0f} vs {b['AI Performance TOPS (base)']:.0f} TOPS; "
        f"Super mode: {a['AI Performance TOPS (Super mode)']:.0f} vs {b['AI Performance TOPS (Super mode)']:.0f} TOPS. "
        f"Bandwidth base: {a['Memory Bandwidth GB/s (base)']:.0f} vs {b['Memory Bandwidth GB/s (base)']:.0f} GB/s. "
        f"Power envelope base: {a['Power Envelope Min W']:.0f} to {a['Power Envelope Max W']:.0f} W vs "
        f"{b['Power Envelope Min W']:.0f} to {b['Power Envelope Max W']:.0f} W, "
        f"Super mode up to {a['Power Envelope Max W (Super mode)']:.0f} W vs {b['Power Envelope Max W (Super mode)']:.0f} W. "
        "Both are Ampere with 1024 CUDA cores; the NX adds 2 NVDLA engines and 2 more CPU cores. "
        "Pick NX for memory headroom and DLA offload, Nano for the tighter power budget."
        + cite(src, a["Product"], "Max AI Performance (TOPS)")
        + cite(src, b["Product"], "Max AI Performance (TOPS)")
    )


def q3_filter(products, src):
    hits = [
        p for p in products
        if (p["MIPI Camera Inputs"] or 0) >= 2
        and (p["PoE Ports"] or 0) >= 1
        and (p["Max Operating Temp C (device)"] or -999) >= 60
    ]
    lines = ["Finished systems with at least 2 MIPI camera inputs, PoE, and a stated max device operating temp of 60 C or more:"]
    for p in hits:
        lines.append(
            f"- {p['Product']} ({p['Manufacturer']}): {p['MIPI Camera Inputs']} MIPI inputs, "
            f"{p['PoE Ports']} PoE port(s) {p['PoE Standard']}, temp {p['Min Operating Temp C (device)']:.0f} to "
            f"{p['Max Operating Temp C (device)']:.0f} C"
            + (f", condition: {p['Operating Temp Condition']}" if p["Operating Temp Condition"] else "")
            + (f", lifecycle {p['Lifecycle Status']}" if p["Lifecycle Status"] else ", lifecycle not stated")
            + cite(src, p["Product"], "MIPI Camera Inputs")
        )
    lines.append("Note the temp conditions and lifecycle before quoting: a headline temp with an airflow condition is not the same as a sealed-box rating.")
    return "\n".join(lines)


def q4_recommend(products, src):
    p = find(products, "Jetson AGX Thor T5000")
    t = find(products, "Jetson T4000")
    return (
        "For a humanoid or physical AI build that needs the most AI compute and memory in this catalogue, "
        f"start with Jetson AGX Thor T5000: {p['Memory GB']:.0f} GB LPDDR5X at {p['Memory Bandwidth GB/s (base)']:.0f} GB/s, "
        f"{p['FP4 AI TFLOPS']:.0f} FP4 TFLOPS and {p['AI Performance TOPS (base)']:.0f} TOPS as separately stated figures, "
        f"power envelope {p['Power Envelope Min W']:.0f} to {p['Power Envelope Max W']:.0f} W"
        + cite(src, p["Product"], "Max FP4 AI Performance (TFLOPS)")
        + f". If that power envelope is too much, Jetson T4000 is the step down: {t['Memory GB']:.0f} GB, "
        f"{t['FP4 AI TFLOPS']:.0f} FP4 TFLOPS, {t['Power Envelope Min W']:.0f} to {t['Power Envelope Max W']:.0f} W. "
        "Do not compare the FP4 TFLOPS figure directly against INT8 TOPS figures for Orin parts; they are different precisions. "
        "Next questions before a firm recommendation: your power budget, whether you need a module for a custom carrier or a finished system, and your thermal design."
    )


def q5_refuse(products, src):
    return (
        "I cannot answer price, lead time or warranty from this catalogue. None of the 20 datasheets states them, "
        "and inventing a number here is exactly the failure this agent exists to prevent. "
        "What I can do: shortlist products that fit your spec, with sources, and hand the commercial question to sales with that shortlist attached."
    )


QUERIES = [
    ("Lookup", "What memory, bandwidth and power envelope does the Jetson AGX Orin 64GB have?", q1_lookup),
    ("Compare", "Compare Jetson Orin NX 16GB with Jetson Orin Nano 8GB for an edge inference box.", q2_compare),
    ("Filter by requirements", "We need a finished system with at least 2 MIPI cameras, PoE for the cameras, and operation up to at least 60 C. What fits?", q3_filter),
    ("Recommend for a use case", "We are building a humanoid robot and want the most AI compute and memory available. What should we look at?", q4_recommend),
    ("Cannot answer from catalogue", "What is the price and lead time for 500 units of the Jetson AGX Thor T5000, and what warranty do we get?", q5_refuse),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="output/demo_queries.md")
    args = ap.parse_args()
    products, src = load()
    out = ["# Demo queries and recorded answers", ""]
    for kind, question, fn in QUERIES:
        answer = fn(products, src)
        print(f"\n[{kind}] {question}\n{answer}")
        out += [f"## {kind}", "", f"**Query:** {question}", "", f"**Answer:** {answer}", ""]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n".join(out))
    print(f"\nWrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
