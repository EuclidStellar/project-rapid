"""Smoke tests: catalogue shape, known values, no LLM imports."""
import re
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]


def catalogue():
    wb = load_workbook(ROOT / "output/nvidia_marketplace_catalogue.xlsx", data_only=True)
    ws = wb["Catalogue"]
    headers = [c.value for c in ws[1]]
    return [dict(zip(headers, r)) for r in ws.iter_rows(min_row=2, values_only=True)], wb


def test_twenty_products():
    rows, _ = catalogue()
    assert len(rows) == 20


def test_known_values():
    rows, _ = catalogue()
    by = {r["Product"]: r for r in rows}
    assert by["Jetson AGX Orin 64GB"]["Memory Bandwidth GB/s (base)"] == 204.8
    assert by["Jetson Orin NX 16GB"]["AI Performance TOPS (Super mode)"] == 157
    assert by["Jetson Nano"]["AI Performance TOPS (base)"] is None  # not stated, not invented
    assert by["reComputer Industrial J2012"]["Lifecycle Status"] == "EOL"
    assert by["EAC-2100"]["GMSL Camera Inputs"] == 4


def test_sources_cover_every_spec_row():
    _, wb = catalogue()
    assert wb["Sources"].max_row - 1 == 466


def test_no_llm_calls_in_pipeline():
    code = (ROOT / "src/pipeline.py").read_text().lower()
    for banned in ["openai", "anthropic", "requests.post", "urllib.request"]:
        assert banned not in code
    assert not re.search(r"api[_-]?key", code)
