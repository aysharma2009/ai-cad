"""Extract the eight major external solids from the pinned SDS Falcon STEP."""
import hashlib
import sys
from pathlib import Path

import cadquery as cq

from .mechanism_geometry import add, write_step

# Positions in the supplier's STEP shape traversal. The raw digest is recorded
# alongside the derived export so a different source cannot silently reuse them.
SELECTION = {
    42: "Drive motor", 44: "Steering motor", 129: "Main plate",
    65: "Wheel tread", 64: "Wheel", 127: "Top motor plate",
    110: "Upper turret", 128: "Lower plate",
}


def prepare(source, destination, expected_digest):
    with Path(source).open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != expected_digest:
            raise ValueError("Supplier MK4i STEP does not match the selected source")
    solids = cq.importers.importStep(str(source)).solids().vals()
    if len(solids) != 135:
        raise ValueError("Unexpected supplier MK4i solid count")
    model = cq.Assembly(name="SDS MK4i External Fit Envelope")
    for index, name in SELECTION.items():
        add(model, name, solids[index - 1].rotate((0, 0, 0), (1, 0, 0), 90),
            "rubber" if index == 65 else "steel")
    write_step(model, destination)


if __name__ == "__main__":
    prepare(*sys.argv[1:4])
