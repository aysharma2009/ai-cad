"""Build the Stage 1B gearbox using pinned FRCDesignLib components."""
import math
import sys
from itertools import combinations
from pathlib import Path

import cadquery as cq
from .load_step import load_component

INCH = 25.4
TAU = math.tau
CLEARANCE = 0.196
SHAFT = 13.75 / INCH
WEB = 0.25
PLATE_GAP = 0.75
FRONT = WEB + PLATE_GAP
FALCON_SHAFT_SHOULDER_MM = 4.6375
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


def pattern_angle(shape, count, radius_mm, *, through_opening=False):
    """Find a tooth or bore-corner centerline in a periodic cross section."""
    samples = []
    span = TAU / count
    for index in range(120):
        angle = span * index / 120
        inside = shape.isInside(cq.Vector(radius_mm * math.cos(angle), radius_mm * math.sin(angle), 0))
        if inside != through_opening:
            samples.append(angle * count)
    if not 0 < len(samples) < 120:
        raise ValueError("Could not identify the selected circular feature pattern")
    return math.atan2(sum(map(math.sin, samples)), sum(map(math.cos, samples))) / count


def placed_gear(key, teeth, target_angle):
    # Both pinned library exports use +Y as their axial datum.
    gear = load_component(key).rotate((0, 0, 0), (1, 0, 0), 90)
    tooth = pattern_angle(gear, teeth, teeth / (2 * 20) * INCH)
    return gear.rotate((0, 0, 0), (0, 0, 1), target_angle - math.degrees(tooth))


def rounded_hex_shaft(gear):
    corner = pattern_angle(gear, 6, 6.6, through_opening=True)
    circumradius = 0.499 / math.sqrt(3)
    points = [(circumradius * INCH * math.cos(corner + index * TAU / 6),
               circumradius * INCH * math.sin(corner + index * TAU / 6)) for index in range(6)]
    hex_stock = cq.Workplane("XY", origin=(0, 0, -0.2 * INCH)).polyline(points).close().extrude(4 * INCH).val()
    shaft = hex_stock.intersect(pin(OUTPUT, SHAFT, -0.2, 4))
    return shaft.cut(pin(OUTPUT, 0.191, 3.29, 0.52)), corner


def check_overlap(first, second, label, tolerance_mm3=0.05):
    volume = first.intersect(second).Volume()
    if volume > tolerance_mm3:
        raise ValueError(f"{label} overlap is {volume:.4f} mm³")
    return volume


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
    def add(name, shape, material="steel", location=None):
        if len(shape.Solids()) != 1 or not shape.isValid() or shape.Volume() <= 0:
            raise ValueError(f"{name} is not a single valid solid")
        model.add(shape, name=name, color=colors[material], loc=location)

    def install(key, name, point, z, material="steel"):
        part = load_component(key)
        add(name, part, material, cq.Location(vector(*point, z)))
        return part.translate(vector(*point, z))

    gear = placed_gear("vex-60t-aluminum-spur-20dp", 60, 90)
    pinion = placed_gear("wcp-12t-falcon-pinion-20dp", 12, 270 + 180 / 12)
    rear_spacer_specs = [
        ("falcon-spacer-0625", "1/16 in Falcon Spacer"),
        ("falcon-spacer-125", "1/8 in Falcon Spacer"),
    ]
    shoulder = FALCON_SHAFT_SHOULDER_MM / INCH
    pinion_rear = shoulder + sum(load_component(key).BoundingBox().zlen / INCH for key, _ in rear_spacer_specs)
    pinion_bounds = pinion.BoundingBox()
    pinion_front = pinion_rear + pinion_bounds.zlen / INCH
    gear_position = cq.Location(vector(*OUTPUT, WEB + PLATE_GAP / 2))
    pinion_position = cq.Location(vector(*INPUT, pinion_rear - pinion_bounds.zmin / INCH))
    gear_in_place = gear.moved(gear_position)
    pinion_in_place = pinion.moved(pinion_position)
    shaft, shaft_corner = rounded_hex_shaft(gear)
    mesh_overlap = check_overlap(gear_in_place, pinion_in_place, "Gear and pinion")
    shaft_overlap = check_overlap(gear_in_place, shaft, "Gear bore and rounded-hex shaft")

    common = [(point, CLEARANCE) for point in TIES] + [(OUTPUT, 1.125)]
    motor_openings = [(point, CLEARANCE) for point in MOTOR_HOLES]
    rear_plate = plate(0, common + motor_openings + [(INPUT, 1.25)])
    outer_plate = plate(FRONT, common + [(INPUT, 2.35)])
    for plate_solid in (rear_plate, outer_plate):
        check_overlap(plate_solid, gear_in_place, "Output gear and plate")
        check_overlap(plate_solid, pinion_in_place, "Pinion and plate")
    add("Motor Plate", rear_plate, "aluminum")
    add("Outer Plate", outer_plate, "aluminum")
    add("4 in Rounded Hex Output Shaft", shaft)
    for index, point in enumerate(TIES, 1):
        add(f"Standoff {index}", ring(point, 0.375, CLEARANCE, WEB, PLATE_GAP), "aluminum")
        tie_screw = install("10-32-bhcs-150", f"Through Screw {index}", point, FRONT + WEB, "hardware")
        install("10-32-locknut", f"Locknut {index}", point, 0, "hardware")
        check_overlap(rear_plate, tie_screw, "Tie screw and motor plate")
        check_overlap(outer_plate, tie_screw, "Tie screw and outer plate")
    bearing = load_component("rounded-hex-flanged-bearing")
    rear_bearing = bearing.rotate((0, 0, 0), (1, 0, 0), 180).translate(vector(*OUTPUT, WEB))
    front_bearing = bearing.translate(vector(*OUTPUT, FRONT))
    add("Rear Flanged Output Bearing", rear_bearing)
    add("Front Flanged Output Bearing", front_bearing)
    check_overlap(rear_plate, rear_bearing, "Rear bearing seat")
    check_overlap(outer_plate, front_bearing, "Front bearing seat")
    check_overlap(shaft, rear_bearing, "Output shaft and rear bearing")
    check_overlap(shaft, front_bearing, "Output shaft and front bearing")

    motor_shaft, motor_body = sorted(load_component("falcon-500-long").Solids(), key=lambda solid: solid.BoundingBox().xlen)
    add("Falcon 500 Motor Body", motor_body, "motor", cq.Location(vector(*INPUT)))
    check_overlap(rear_plate, motor_body.translate(vector(*INPUT)), "Motor boss and motor plate")
    spline_pitch_radius = 3.5
    motor_tooth = pattern_angle(motor_shaft.translate((0, 0, -19)), 14, spline_pitch_radius)
    pinion_bore = pattern_angle(pinion, 14, spline_pitch_radius, through_opening=True)
    motor_shaft = motor_shaft.rotate((0, 0, 0), (0, 0, 1), math.degrees(pinion_bore - motor_tooth))
    placed_motor_shaft = motor_shaft.translate(vector(*INPUT))
    spline_overlap = check_overlap(pinion_in_place, placed_motor_shaft, "Pinion bore and Falcon spline")
    add("Falcon Long Splined Shaft", motor_shaft, location=cq.Location(vector(*INPUT)))
    for index, point in enumerate(MOTOR_HOLES, 1):
        motor_screw = install("10-32-bhcs-050", f"Motor Mounting Screw {index}", point, WEB, "hardware")
        check_overlap(rear_plate, motor_screw, "Motor screw and motor plate")
    start = shoulder
    for key, label in rear_spacer_specs:
        size = load_component(key).BoundingBox()
        placed = install(key, label, INPUT, start - size.zmin / INCH, "polymer")
        check_overlap(placed, placed_motor_shaft, f"{label} and Falcon shaft")
        start += size.zlen / INCH
    front_spacer = load_component("falcon-spacer-250").BoundingBox()
    placed = install("falcon-spacer-250", "1/4 in Falcon Spacer", INPUT, pinion_front - front_spacer.zmin / INCH, "polymer")
    check_overlap(placed, placed_motor_shaft, "Front spacer and Falcon shaft")
    retention_face = pinion_front + front_spacer.zlen / INCH
    install("8-32-bhcs-375", "Falcon Shaft Retention Screw", INPUT, retention_face, "hardware")
    add("WCP 12T Falcon Pinion", pinion, location=pinion_position)
    add("VEX 60T Aluminum Output Gear", gear, "gear", location=gear_position)
    spacer = load_component("output-hex-spacer-125")
    spacer_corner = pattern_angle(spacer.translate(vector(0, 0, -0.0625)), 6, 6.6, through_opening=True)
    spacer = spacer.rotate((0, 0, 0), (0, 0, 1), math.degrees(shaft_corner - spacer_corner))
    for label, z in [("Rear Output Spacer", WEB), ("Front Output Spacer", FRONT - 0.125)]:
        placed = spacer.translate(vector(*OUTPUT, z))
        check_overlap(placed, shaft, "Output spacer and shaft")
        check_overlap(placed, gear_in_place, "Output spacer and gear")
        add(label, spacer, "polymer", cq.Location(vector(*OUTPUT, z)))
    end_screw = install("10-32-shaft-end-screw", "Output Shaft End Screw", OUTPUT, 3.8, "hardware")
    check_overlap(end_screw, shaft, "Output shaft end screw")
    print(f"Center distance: {math.dist(INPUT, OUTPUT):.3f} in")
    output_play = PLATE_GAP - (gear.BoundingBox().zlen + 2 * spacer.BoundingBox().zlen) / INCH
    print(f"Nominal output gear axial play: {output_play:.4f} in")
    print(f"Overlap in mm^3: gear mesh {mesh_overlap:.6f}, output bore {shaft_overlap:.6f}, Falcon spline {spline_overlap:.6f}.")
    return model

if __name__ == "__main__":
    destination = Path(sys.argv[1])
    model = assembly()
    model.export(str(destination))
    reimported = cq.importers.importStep(str(destination))
    solids = reimported.solids().vals()
    assert len(model.children) == len(solids) == 30
    assert all(solid.isValid() for solid in solids)
    print(f"Exported and reimported {len(solids)} valid solids: {destination}")

