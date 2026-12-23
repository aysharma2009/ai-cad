"""Load a pinned FRCDesignLib STEP part or purchased subassembly."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
CATALOG = json.loads((HERE / "frcdesignlib.json").read_text(encoding="utf-8"))


@lru_cache
def load_component(key, cache_dir=HERE / ".cache"):
    entry = CATALOG[key]
    source = Path(cache_dir) / entry["step_file"]
    if not source.is_file():
        raise FileNotFoundError(f"{entry['name']}: export the pinned STEP into {source}")
    with source.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if digest != entry["sha256"]:
        raise ValueError(f"{source.name} differs from the verified export. Check its source and configuration.")
    solids = cq.importers.importStep(str(source)).solids().vals()
    expected = entry.get("solid_count", 1)
    if len(solids) != expected or any(not solid.isValid() or solid.Volume() <= 0 for solid in solids):
        raise ValueError(f"{entry['name']}: expected {expected} valid solid(s)")
    return solids[0] if expected == 1 else cq.Compound.makeCompound(solids)
