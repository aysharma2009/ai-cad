"""Rebuild the Stage 1B practice gearbox as individual analytic STEP solids."""
import math
import sys
from itertools import combinations
from pathlib import Path

import cadquery as cq

INCH = 25.4
TAU = math.tau
CLEARANCE = 0.196
SHAFT = 13.75 / INCH
WEB = 0.25
OUTPUT = (0.0, 0.0)
INPUT = (0.0, (12 + 60) / (2 * 20))
TIES = [(-1.45, -1.05), (1.45, -1.05), (-1.45, 1.15), (1.45, 1.15)]
MOTOR_HOLES = [(-1, INPUT[1]), (1, INPUT[1])]

def vector(x, y, z=0):
    return cq.Vector(x * INCH, y * INCH, z * INCH)

def pin(point, diameter, z, height):
    return cq.Solid.makeCylinder(diameter * INCH / 2, height * INCH, vector(*point, z))

def ring(point, diameter, bore, z, height):
    return pin(point, diameter, z, height).cut(pin(point, bore, z - 0.001, height + 0.002))

def screw(point, z, grip, head=0.31):
    return pin(point, 0.19, z, grip).fuse(pin(point, head, z + grip, 0.11))

def hull_wire(discs):
    """Trace supporting circular arcs and their common outer tangents."""
    angles = {0.0, TAU}
    for (x1, y1, r1), (x2, y2, r2) in combinations(discs, 2):
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length > abs(r1 - r2):
            base = math.atan2(dy, dx)
            offset = math.acos((r1 - r2) / length)
            angles.update(round((base + sign * offset) % TAU, 13) for sign in [-1, 1])
    edges = []
    ordered = sorted(angles)
    previous = first = None
    for start, end in zip(ordered, ordered[1:]):
        if end - start < 1e-8:
            continue
        middle = (start + end) / 2
        x, y, radius = max(discs, key=lambda d: d[0] * math.cos(middle) + d[1] * math.sin(middle) + d[2])
        points = [vector(x + radius * math.cos(a), y + radius * math.sin(a)) for a in (start, middle, end)]
        if previous is not None and (previous - points[0]).Length > 1e-7:
            edges.append(cq.Edge.makeLine(previous, points[0]))
        edges.append(cq.Edge.makeThreePointArc(*points))
        if first is None:
            first = points[0]
        previous = points[-1]
    if (previous - first).Length > 1e-7:
        edges.append(cq.Edge.makeLine(previous, first))
    return cq.Wire.assembleEdges(edges)

def plate(z, holes):
    lands = [(*p, 0.275) for p in TIES] + [(*OUTPUT, 0.825), (*INPUT, 1.25)]
    blank = cq.Solid.extrudeLinear(hull_wire(lands), [], vector(0, 0, WEB)).translate(vector(0, 0, z))
    cutters = (pin(point, diameter, z - 0.001, WEB + 0.002) for point, diameter in holes)
    return blank.cut(*cutters).clean()

def assembly():
    model = cq.Assembly(name="Stage 1B Single Stage Gearbox")
    colors = {
        "aluminum": cq.Color(0.44, 0.62, 0.75),
        "steel": cq.Color(0.55, 0.59, 0.65),
        "hardware": cq.Color(0.32, 0.34, 0.4),
        "motor": cq.Color(0.22, 0.27, 0.37),
        "gear": cq.Color(0.92, 0.65, 0.29),
        "polymer": cq.Color(0.81, 0.80, 0.72),
    }
    def add(name, shape, material="steel"):
        if len(shape.Solids()) != 1 or not shape.isValid() or shape.Volume() <= 0:
            raise ValueError(f"{name} is not a single valid solid")
        model.add(shape, name=name, color=colors[material])

    common = [(point, CLEARANCE) for point in TIES] + [(OUTPUT, 1.125)]
    motor_openings = [(point, CLEARANCE) for point in MOTOR_HOLES]
    add("Motor Plate", plate(0, common + motor_openings + [(INPUT, 1.25)]), "aluminum")
    add("Outer Plate", plate(1, common + [(INPUT, 2.35)]), "aluminum")
    add("4 in Output Shaft Envelope", pin(OUTPUT, SHAFT, -0.2, 4))
    for index, point in enumerate(TIES, 1):
        add(f"Standoff {index}", ring(point, 0.375, CLEARANCE, WEB, 0.75), "aluminum")
        add(f"Through Screw {index}", screw(point, -0.22, 1.47), "hardware")
        add(f"Locknut {index}", ring(point, 0.36, 0.192, -0.18, 0.18), "hardware")
    add("Rear Output Bearing", ring(OUTPUT, 1.125, SHAFT + 0.002, 0, WEB))
    add("Front Output Bearing", ring(OUTPUT, 1.125, SHAFT + 0.002, 1, WEB))
    motor = pin(INPUT, 2.5, -2, 2).cut(*(pin(p, CLEARANCE, -0.4, 0.41) for p in MOTOR_HOLES))
    add("Falcon Motor Envelope", motor, "motor")
    add("Motor Shaft Envelope", pin(INPUT, 0.31, 0, 0.79))
    for index, point in enumerate(MOTOR_HOLES, 1):
        add(f"Motor Mounting Screw {index}", screw(point, -0.25, 0.5), "hardware")
    add("12T Pinion Pitch Envelope", ring(INPUT, 0.6, 0.312, 0.4, 0.375))
    add("60T Output Gear Pitch Envelope", ring(OUTPUT, 3, SHAFT, 0.4, 0.375), "gear")
    add("Rear Output Spacer", ring(OUTPUT, 0.75, SHAFT, WEB, 0.15), "polymer")
    add("Front Output Spacer", ring(OUTPUT, 0.75, SHAFT, 0.775, 0.225), "polymer")
    add("Output Retention Screw Envelope", screw(OUTPUT, 3.65, 0.15), "hardware")
    return model

if __name__ == "__main__":
    destination = Path(sys.argv[1])
    model = assembly()
    model.export(str(destination))
    reimported = cq.importers.importStep(str(destination))
    solids = reimported.solids().vals()
    assert len(model.children) == len(solids) == 26
    assert all(solid.isValid() for solid in solids)
    bounds = reimported.val().BoundingBox()
    assert math.isclose(bounds.zlen / INCH, 5.91, abs_tol=1e-6)
    print(f"Exported and reimported {len(solids)} valid solids: {destination}")

