"""Offline, immutable variable definitions; never document values."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DAFTRA_SOURCE = "https://alazab.com/az/df/vars.json"
FRAPPE_REFERENCE = "https://alazab.com/az/fb/frappe-variable-catalog.json"


def load_daftra():
    data = json.loads((ROOT / "daftra.json").read_text(encoding="utf-8"))
    sections = data["sections"]
    if len(sections) != data["section_count"]:
        raise ValueError("Daftra section count mismatch")
    rows = [
        {"source": "Daftra", "section": section["section"], "label": row["label"],
         "code": row["code"]}
        for section in sections for row in section["variables"]
    ]
    if len(rows) != data["variable_count"]:
        raise ValueError("Daftra variable count mismatch")
    if any(not row["code"].startswith("{%") or not row["code"].endswith("%}") for row in rows):
        raise ValueError("Invalid Daftra code")
    return rows


def load_mappings():
    data = json.loads((ROOT / "mappings.json").read_text(encoding="utf-8"))
    if data["schema_version"] != 1:
        raise ValueError("Unsupported mapping schema")
    return data["mappings"]
