"""Shared stock, plate, belt, and assembly primitives for course builds."""
import math
from pathlib import Path

import cadquery as cq

from .gearbox_demo import INCH, hull_wire, pin, vector

COLORS = {
    "plate": cq.Color(0.38, 0.60, 0.77),
    "motor": cq.Color(0.22, 0.26, 0.33),
    "gear": cq.Color(0.91, 0.64, 0.25),
    "rubber": cq.Color(0.20, 0.24, 0.29),
    "plastic": cq.Color(0.28, 0.66, 0.54),
    "steel": cq.Color(0.62, 0.65, 0.70),
}


def add(model, name, solid, material="steel", location=None):
    if len(solid.Solids()) != 1 or not solid.isValid() or solid.Volume() <= 0:
        raise ValueError(f"{name}: expected a valid solid")
    model.add(solid, name=name, color=COLORS[material], loc=location)
    return solid.moved(location) if location is not None else solid


def box_at(point, dimensions):
    return cq.Solid.makeBox(*(d * INCH for d in dimensions), vector(*point))


def sheet(lands, z, thickness=0.25, holes=()):
    shape = cq.Solid.extrudeLinear(hull_wire(lands), [], vector(0, 0, thickness)).translate(vector(0, 0, z))
    cutters = [pin((x, y), diameter, z - 0.001, thickness + 0.002) for x, y, diameter in holes]
    return shape.cut(*cutters).clean() if cutters else shape


def tube(a, b, center_z, width=1, height=1, wall=0.0625, holes=()):
    length = math.dist(a, b)
    blank = box_at((0, -width / 2, center_z - height / 2), (length, width, height))
    hollow = box_at((-0.001, -width / 2 + wall, center_z - height / 2 + wall),
                    (length + 0.002, width - 2 * wall, height - 2 * wall))
    cuts = [pin((x, 0), diameter, center_z - height, 2 * height) for x, diameter in holes]
    angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return blank.cut(hollow, *cuts).rotate((0, 0, 0), (0, 0, 1), angle).translate(vector(*a))


def belt_length(a, b, center):
    delta = abs(b - a)
    return 2 * math.sqrt(center**2 - delta**2) + math.pi * (a + b) + 2 * delta * math.asin(delta / center)


def belt_layout(teeth_a, teeth_b, belt_teeth, pitch=5 / INCH):
    radii = [n * pitch / math.tau for n in (teeth_a, teeth_b)]
    low, high = sum(radii), pitch * belt_teeth / 2
    if belt_length(*radii, low) > pitch * belt_teeth:
        raise ValueError("Pulley bodies cannot separate at this belt length")
    for _ in range(45):
        middle = (low + high) / 2
        if belt_length(*radii, middle) < pitch * belt_teeth:
            low = middle
        else:
            high = middle
    return radii, (low + high) / 2


def belt_solid(a, b, radii, mid_z, width=9 / INCH, thickness=0.06):
    outer = [(x, y, r + thickness / 2) for (x, y), r in zip((a, b), radii)]
    inner = [(x, y, r - thickness / 2) for (x, y), r in zip((a, b), radii)]
    return sheet(outer, mid_z - width / 2, width).cut(sheet(inner, mid_z - width, 2 * width))


def write_step(model, path):
    path = Path(path)
    model.export(str(path))
    solids = cq.importers.importStep(str(path)).solids().vals()
    if not solids or any(not solid.isValid() or solid.Volume() <= 0 for solid in solids):
        raise ValueError(f"Invalid STEP round trip: {path}")
    count = len(model.toCompound().Solids())
    if len(solids) != count:
        raise ValueError(f"Expected {count} solids, imported {len(solids)}: {path}")
    print(f"{model.name}: {count} verified solids")
    return count
