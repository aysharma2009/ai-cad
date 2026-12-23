"""Stages 1D and 1E in one ground-centered robot coordinate system."""
import math
import sys
from functools import lru_cache
from pathlib import Path

import cadquery as cq

from .gearbox_demo import INCH, check_overlap, pin, vector
from .load_step import load_component
from .mechanism_geometry import add, box_at, sheet, tube, write_step

RAIL_BOTTOM = 1.601
WHEEL_RESERVE = 4.625
PAN_Z = RAIL_BOTTOM - 0.125
PAN_THICKNESS = 0.125


def use_part(model, name, source, style="steel"):
    bodies = source.Solids()
    if len(bodies) == 1:
        return add(model, name, bodies[0], style)
    group = cq.Assembly(name=name)
    for i, solid in enumerate(bodies, 1):
        add(group, f"{name} solid {i}", solid, style)
    model.add(group)
    return source


def flat_orientation(shape):
    b = shape.BoundingBox()
    axis = min(range(3), key=(b.xlen, b.ylen, b.zlen).__getitem__)
    if axis < 2:
        shape = shape.rotate((0, 0, 0), ((0, 1, 0), (1, 0, 0))[axis], 90)
    if shape.BoundingBox().xlen < shape.BoundingBox().ylen:
        shape = shape.rotate((0, 0, 0), (0, 0, 1), 90)
    return shape


def on_pan(model, key, name, at, style="motor"):
    shape = flat_orientation(load_component(key))
    b = shape.BoundingBox()
    shape = shape.translate(vector(*at, PAN_Z + PAN_THICKNESS) - cq.Vector(b.center.x, b.center.y, b.zmin))
    return use_part(model, name, shape, style)


@lru_cache
def module_group():
    module = load_component("sds-mk4i-external")
    ground = -module.BoundingBox().zmin / INCH
    unit = cq.Assembly(name="MK4i external fit group")
    # The supplier motors include a detailed internal model. Preserve their
    # installation envelopes using the cached simplified Falcon motor can.
    can = max(load_component("falcon-500-long").Solids(), key=lambda solid: solid.BoundingBox().xlen)
    can_box = can.BoundingBox()
    for j, solid in enumerate(module.Solids(), 1):
        box = solid.BoundingBox()
        if j <= 2:
            if not math.isclose(box.zlen, can_box.zlen, abs_tol=0.15):
                raise ValueError("Unexpected MK4i motor envelope")
            solid = can.translate(cq.Vector(box.center.x - can_box.center.x, box.center.y - can_box.center.y,
                                            box.zmin - can_box.zmin))
        add(unit, f"Module component {j}", solid.rotate((0, 0, 0), (0, 0, 1), 90))
    return unit, ground


def corner_modules(model, size):
    unit, ground = module_group()
    for i in range(4):
        spin = cq.Location(cq.Vector(), cq.Vector(0, 0, 1), i * 90)
        corner = cq.Location(vector(size / 2, size / 2, ground))
        model.add(unit, name=f"MK4i module {i + 1}", loc=spin * corner)


def bellypan(size, detailed):
    half = size / 2
    part = box_at((-half, -half, PAN_Z), (size, size, PAN_THICKNESS))
    cuts = []
    corner = WHEEL_RESERVE + 0.15
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = -half - 0.01 if sx < 0 else half - corner
            y = -half - 0.01 if sy < 0 else half - corner
            cuts.append(box_at((x, y, PAN_Z - 0.01), (corner + 0.02, corner + 0.02, 0.16)))
    for x in [-half + 1.25, half - 1.25]:
        for y in (-5, 0, 5):
            cuts.append(pin((x, y), 0.196, PAN_Z - 0.01, 0.16))
    if detailed:
        for y in (1.95, 9.05):
            cuts.append(box_at((2.3, y - 0.13, PAN_Z - 0.01), (2.1, 0.26, 0.16)))
        for x in (-9.2, 9.2):
            cuts.append(sheet([(x - 1.3, 2.45, 0.28), (x + 1.3, 3.15, 0.28)],
                              PAN_Z - 0.01, 0.16))
    return part.cut(*cuts).clean()


def structure(size=26, detailed=False):
    if size <= 2 * WHEEL_RESERVE + 2:
        raise ValueError("Frame must have room for the wheel envelopes and rails")
    name = "1E Drivebase and Subsystems" if detailed else "1D Top Down Swerve Drivebase"
    model = cq.Assembly(name=name)
    half = size / 2
    end = half - WHEEL_RESERVE
    for i in range(4):
        part = tube((-end, half - 0.5), (end, half - 0.5), RAIL_BOTTOM + 1,
                    width=1, height=2, wall=0.125,
                    holes=[(0.25 + 0.5 * j, 0.196) for j in range(math.floor((2 * end - 0.5) / 0.5) + 1)])
        part = part.rotate((0, 0, 0), (0, 0, 1), i * 90)
        add(model, f"2x1 perimeter rail {i + 1}", part, "plate")
    add(model, "2x2 cross rail", tube((-half + 1, 0), (half - 1, 0), RAIL_BOTTOM + 1.0, width=2, height=2), "plate")
    for i, x in enumerate((-half + 1, half - 1), 1):
        holes = [(x, -0.66, 0.196), (x, 0.66, 0.196), (x * 0.93, 0.0, 0.196)]
        add(model, f"Cross rail gusset {i}", sheet([(px, py, 0.30) for px, py, _ in holes],
                                                   RAIL_BOTTOM + 2, 0.125, holes), "plate")
    add(model, "Pocketed bellypan" if detailed else "Bellypan", bellypan(size, detailed), "plate")
    corner_modules(model, size)
    return model


def full_robot():
    model = cq.Assembly(name="1D Robot Integration Practice")
    model.add(structure())
    payload = cq.Assembly(name="Scoring subsystem mounting envelope")
    for x in (-5, 5):
        add(payload, f"Scoring tower at x={x:g}", box_at((x - 0.5, 1.1, RAIL_BOTTOM + 2), (1, 1, 31)), "plate")
    add(payload, "Scoring crossbar envelope", tube((-5, 1.6), (5, 1.6), 33.5, width=1, height=1), "plate")
    model.add(payload)
    return model


def details():
    model = structure(detailed=True)
    placement = (3.35, 5.5)
    battery = on_pan(model, "frc-robot-battery", "Robot battery", placement)
    b = battery.BoundingBox()
    plate_z = PAN_Z + 2.00
    clamp = box_at((placement[0] - 4.25, placement[1] - 3.95, plate_z), (8.5, 7.9, 0.125))
    pocket = box_at((placement[0] - 7.225 / 2, placement[1] - 6.705 / 2, plate_z - 0.01),
                    (7.225, 6.705, 0.15))
    frame = clamp.cut(pocket)
    points = [(placement[0] + sx * 3.95, placement[1] + sy * 3.55) for sx in (-1, 1) for sy in (-1, 1)]
    for i, point in enumerate(points, 1):
        frame = frame.cut(pin(point, 0.196, plate_z - 0.01, 0.15))
        stand = pin(point, 0.375, PAN_Z + PAN_THICKNESS, plate_z - PAN_Z - PAN_THICKNESS)
        stand = stand.cut(pin(point, 0.196, PAN_Z + PAN_THICKNESS - 0.01, plate_z - PAN_Z))
        add(model, f"Battery hold-down spacer {i}", stand, "plate")
    check_overlap(frame, battery, "Battery capture opening")
    add(model, "1/8 in battery capture plate", frame, "plate")
    top = b.zmax / INCH
    strap = box_at((placement[0] - 1, 1.91, top + 0.02), (2, 7.18, 0.07))
    for y in (1.91, 9.02):
        strap = strap.fuse(box_at((placement[0] - 1, y, PAN_Z - 0.03), (2, 0.07, top - PAN_Z + 0.12)))
    add(model, "2 in battery strap envelope", strap, "plastic")

    pdh = on_pan(model, "rev-pdh", "Power Distribution Hub", (-4.8, -5.1))
    breaker = on_pan(model, "frc-120a-breaker", "Main breaker", (9.5, -3.4))
    rsl_at = (-11.3, 0.0)
    rsl_z = RAIL_BOTTOM + 2.125
    use_part(model, "Robot signal light", load_component("frc-rsl").translate(vector(*rsl_at, rsl_z)), "plastic")
    add(model, "RSL mounting plate", sheet([(-11.3, 0, 0.8), (-12.45, 0, 0.4)],
                                          rsl_z - 0.125, 0.125, [(*rsl_at, 0.7)]), "plate")
    # Local envelope reserves connector access independently of the bellypan pocketing.
    controller = add(model, "roboRIO mounting envelope",
                     box_at((2.0, -7.0, PAN_Z + PAN_THICKNESS), (5.6, 4.0, 1.5)), "motor")
    for item in (pdh, breaker, controller):
        check_overlap(item, battery, "Battery service space")
    check_overlap(pdh, controller, "Electronics spacing")
    check_overlap(breaker, controller, "Main breaker clearance")
    for i in range(4):
        half = 13
        board = box_at((-half, half + 0.25, 0.75), (26, 0.75, 5))
        foam = box_at((-half, half + 1.0, 0.75), (26, 2.5, 5))
        for name, shape, style in [("Plywood", board, "gear"), ("Foam envelope", foam, "plastic")]:
            add(model, f"Bumper {i + 1} {name}", shape.rotate((0, 0, 0), (0, 0, 1), i * 90), style)
        for j, x in enumerate((-6.8, 6.8), 1):
            bracket = sheet([(x, 13.65, 0.42), (x, 12.3, 0.42)], 2.2, 0.1875)
            slot = sheet([(x, 13.65, 0.11), (x, 13.35, 0.11)], 2.18, 0.23)
            add(model, f"Bumper {i + 1} slotted mount {j}", bracket.cut(slot).rotate((0, 0, 0), (0, 0, 1), i * 90), "plate")
    return model


if __name__ == "__main__":
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    for build, filename in [
        (structure, "1D 26 in Drivebase"),
        (lambda: structure(28), "1D 28 in Layout Edit"),
        (full_robot, "1D Top Level Robot"),
        (details, "1E Drivebase and Subsystems"),
    ]:
        write_step(build(), output / f"{filename}.step")
