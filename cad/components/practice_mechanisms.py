"""CadQuery practice builds for Stage 1C. Coordinates and dimensions are in inches."""
import math
import sys
from pathlib import Path

import cadquery as cq

from .gearbox_demo import INCH, WEB, check_overlap, pin, placed_gear, ring, vector
from .load_step import load_component
from .mechanism_geometry import add, belt_layout, belt_length, belt_solid, box_at, sheet, tube, write_step
from .two_stage_gearbox import hex_angle, make_shaft


def location(point, z):
    return cq.Location(vector(*point, z))


def coaxial(key, diameter):
    """Normalize a symmetric wheel or pulley so its axis is +Z and its midplane is zero."""
    part = load_component(key)
    count = len(part.Solids())
    if count != 1:
        raise ValueError(f"{key}: expected a single configured wheel or pulley")
    b = part.BoundingBox()
    axis = min(range(3), key=(b.xlen, b.ylen, b.zlen).__getitem__)
    if axis < 2:
        part = part.rotate((0, 0, 0), ((0, 1, 0), (1, 0, 0))[axis], 90)
    b = part.BoundingBox()
    if abs(max(b.xlen, b.ylen) / INCH - diameter) > 0.20:
        raise ValueError(f"{key}: unexpected outside diameter")
    return part.translate(-b.center)


def fit(model, name, solid, point, z, material="steel"):
    return add(model, name, solid, material, location(point, z))


def plate_pair(model, lands, holes, span, material="plate"):
    return [add(model, f"{side} side plate", sheet(lands, z, WEB, holes), material)
            for side, z in (("First", -span / 2 - WEB), ("Second", span / 2))]


def collar(model, label, at, ends):
    stock = load_component("rounded-hex-flanged-bearing")
    for index, z in enumerate(ends):
        flipped = stock.rotate((0, 0, 0), (1, 0, 0), 180) if index == 0 else stock
        fit(model, f"{label} bearing {index + 1}", flipped, at, z)


def motor(model, image, point, z):
    shaft, body = sorted(load_component("falcon-500-long").Solids(), key=lambda solid: solid.BoundingBox().xlen)
    fit(model, f"{image} Falcon body", body, point, z, "motor")
    fit(model, f"{image} Falcon shaft", shaft, point, z)


def pulley_envelope(model, name, at, radius, z, width=9 / INCH):
    return add(model, name, ring(at, 2 * radius - 0.04, 0.54, z - width / 2, width), "gear")


def loop(model, name, a, b, n_a, n_b, length_teeth, z, width=9 / INCH, slack=0, draw_pulleys=True):
    radii, nominal = belt_layout(n_a, n_b, length_teeth)
    if not math.isclose(math.dist(a, b), nominal - slack, abs_tol=1e-6):
        raise ValueError(f"{name}: inconsistent shaft spacing")
    if not math.isclose(belt_length(*radii, nominal) * INCH, length_teeth * 5, abs_tol=1e-7):
        raise ValueError(f"{name}: invalid nominal belt length")
    add(model, name, belt_solid(a, b, radii, z, width), "rubber")
    if draw_pulleys:
        for label, point, radius in zip(("driver", "driven"), (a, b), radii):
            pulley_envelope(model, f"{name} {label}", point, radius, z, width)


def vertical_stock(point, width, wall, z, length, depth=None):
    depth = width if depth is None else depth
    x, y = point
    return box_at((x - width / 2, y - depth / 2, z), (width, depth, length)).cut(
        box_at((x - width / 2 + wall, y - depth / 2 + wall, z - 0.001),
               (width - 2 * wall, depth - 2 * wall, length + 0.002)))


def flat_intake(span=12):
    model = cq.Assembly(name="1C1 Flat Intake")
    _, center = belt_layout(12, 30, 65)
    wheel_axis = (0, 1.6)
    motor_axis = (center, 1.6)
    frame = [(-1.2, 0.0), (center + 1, 0)]
    tube_anchors = [(x, 0) for x, _ in frame]
    holes = [(*wheel_axis, 1.125), (*motor_axis, 1.25)] + [(*p, 0.196) for p in tube_anchors]
    lands = [(*p, 0.45) for p in tube_anchors] + [(*wheel_axis, 0.78), (*motor_axis, 1.27)]
    plates = plate_pair(model, lands, holes, span)
    for i, point in enumerate(frame, 1):
        cross = add(model, f"Cross tube {i}", vertical_stock(point, 1, 0.0625, -span / 2, span), "plate")
        check_overlap(cross, plates[0], "Cross rail end")
        for end in (-1, 1):
            plug = box_at((point[0] - 0.425, -0.425, end * (span / 2 - 0.35) - 0.35), (0.85, 0.85, 0.7))
            add(model, f"Tube plug {i} end {end}", plug, "plate")
    for side in (-1, 1):
        add(model, f"Lower side rail {side}", tube((-0.7, 0), (center + 0.5, 0), side * (span / 2 - 0.5),
                                                   width=1, height=1), "plate")
    add(model, "Intake floor panel", box_at((-1.2, 0.50, -span / 2), (center + 2.2, 0.08, span)), "plastic")
    collar(model, "Intake wheel shaft", wheel_axis, (-span / 2 - WEB, span / 2))
    add(model, "Live hex wheel shaft", make_shaft(wheel_axis, 0, -span / 2 - 0.4, span / 2 + 1.2))
    wheel = coaxial("wcp-2in-flex-30a", 2)
    for i in range(6):
        z = (i - 2.5) * (span - 3) / 5
        fit(model, f"2 in compliant wheel {i + 1}", wheel, wheel_axis, z, "rubber")
    motor(model, "Intake", motor_axis, span / 2)
    belt_z = span / 2 + 0.62
    for key, title, p, diameter in [
        ("falcon-12t-htd5-9", "12T Falcon pulley", motor_axis, 0.906),
        ("hex-30t-htd5-9", "30T hex pulley", wheel_axis, 2.0),
    ]:
        fit(model, title, coaxial(key, diameter), p, belt_z, "gear")
    loop(model, "65T intake belt", wheel_axis, motor_axis, 30, 12, 65, belt_z, draw_pulleys=False)
    return model


def dead_rollers(vertical=False):
    span, first_belt, drive_belt, slack = (7, 50, 60, 0.015) if vertical else (24, 45, 70, 0)
    _, roller_nominal = belt_layout(24, 24, first_belt)
    _, drive_nominal = belt_layout(24, 12, drive_belt)
    step = roller_nominal - slack
    model = cq.Assembly(name="1C7 Vertical Rollers" if vertical else "1C2 Dead Axle Rollers")
    for side in ((-1, 1) if vertical else (1,)):
        rollers = [(side * (3.2 if vertical else 0.0), i * step) for i in range(3)]
        drive = (rollers[0][0] + side * (drive_nominal - slack), 0)
        anchor = (drive[0], 2.2)
        lands = [(*p, 0.66) for p in rollers] + [(*drive, 1.25), (*anchor, 0.63)]
        holes = [(*p, 0.196) for p in rollers] + [(*drive, 1.25), (*anchor, 0.196)]
        for z in (-span / 2 - WEB, span / 2):
            add(model, f"{side} roller support {z:g}", sheet(lands, z, WEB, holes), "plastic")
        add(model, f"{side} support tube", vertical_stock(anchor, 1, 0.0625, -span / 2, span), "plate")
        for i, p in enumerate(rollers, 1):
            add(model, f"{side} fixed axle {i}", pin(p, 0.19, -span / 2 - WEB, span + 2 * WEB))
            add(model, f"{side} roller shell {i}", ring(p, 2, 1.75, -span / 2 + 0.4, span - 0.8), "rubber")
            for end in (-1, 1):
                add(model, f"{side} rotating roller endcap {i} side {end}",
                    ring(p, 1.50, 0.25, end * (span / 2 - 0.22) - 0.15, 0.30), "plastic")
                add(model, f"{side} roller bearing {i} side {end}",
                    ring(p, 0.25, 0.19, end * (span / 2 - 0.22) - 0.10, 0.20))
        motor(model, f"{side} roller drive", drive, span / 2)
        loop(model, f"{side} motor to first roller belt", rollers[0], drive, 24, 12, drive_belt, span / 2 + 0.63, slack=slack)
        loop(model, f"{side} first roller transfer", *rollers[:2], 24, 24, first_belt, span / 2 + 1.2, slack=slack)
        loop(model, f"{side} second roller transfer", *rollers[1:], 24, 24, first_belt, -span / 2 - 0.40, slack=slack)
    return model


def arc_strip(center, outer_r, inner_r, angles, z, span):
    def point(radius, angle):
        a = math.radians(angle)
        return tuple((pos + radius * i) * INCH for pos, i in zip(center, (math.cos(a), math.sin(a))))
    a, b = angles
    middle = (a + b) / 2
    return (cq.Workplane("XY", origin=(0, 0, z * INCH))
            .moveTo(*point(outer_r, a)).threePointArc(point(outer_r, middle), point(outer_r, b))
            .lineTo(*point(inner_r, b)).threePointArc(point(inner_r, middle), point(inner_r, a))
            .close().extrude(span * INCH).val())


def small_ball_shooter():
    model = cq.Assembly(name="1C3 Ball Shooter")
    span, flywheel, feeder = 2.75, (0, 0), (-3.45, -2.1)
    _, primary = belt_layout(24, 24, 115)
    _, secondary = belt_layout(18, 36, 85)
    motors = [(-primary, 0), (feeder[0], feeder[1] - secondary)]
    lands = [(*flywheel, 0.82), (*feeder, 0.80)] + [(*p, 1.25) for p in motors] + [(0.6, 3.9, 0.38), (-2.1, 3.1, 0.38)]
    holes = [(*p, 1.125) for p in (flywheel, feeder)] + [(*p, 1.25) for p in motors]
    plate_pair(model, lands, holes, span)
    for name, p, key, dia in [
        ("Flywheel", flywheel, "am-4in-stealth-35a", 4), ("Feeder", feeder, "am-2in-stealth-35a", 2),
    ]:
        collar(model, name, p, (-span / 2 - WEB, span / 2))
        add(model, f"{name} hex shaft", make_shaft(p, 0, -span / 2 - 0.3, span / 2 + 1))
        fit(model, f"{name} sourced wheel", coaxial(key, dia), p, 0, "rubber")
    compression = 0.18
    surface = 2 + 2.5 - compression
    add(model, "Printed hood and ramp contact arc", arc_strip(flywheel, surface + 0.16, surface, (12, 142), -span / 2, span), "plastic")
    add(model, "Feeder ramp cross brace", box_at((-4.6, -3.1, -span / 2), (2.05, 0.20, span)), "plastic")
    for i, (point, roller, n_a, n_b, teeth) in enumerate(zip(motors, (flywheel, feeder), (24, 18), (24, 36), (115, 85)), 1):
        motor(model, f"Practice motor {i}", point, span / 2)
        loop(model, f"Shooter belt {i}", point, roller, n_a, n_b, teeth, span / 2 + 0.62)
    return model


def telescoping_hook(extension=0):
    model = cq.Assembly(name="1C4 Telescoping Hook")
    outer = add(model, "16 in outer tube", vertical_stock((0, 0), 2, 0.0625, 0, 16), "plate")
    inner = add(model, "18 in moving tube", vertical_stock((0, 0), 1.5, 0.0625, 2 + extension, 18), "plate")
    if 16 - (2 + extension) < 3:
        raise ValueError("Insufficient modeled overlap at top travel")
    check_overlap(inner, outer, "Telescoping tubes")
    for z in (1, 14.8):
        block = box_at((-0.935, -0.935, z), (1.87, 1.87, 0.75)).cut(
            box_at((-0.77, -0.77, z - 0.01), (1.54, 1.54, 0.77)))
        add(model, f"Slide block {z:g}", block, "plastic")
        check_overlap(block, inner, "Moving tube and slide block")
    z = 19.3 + extension
    add(model, "Printed top crush block", box_at((-0.677, -0.677, z), (1.354, 1.354, 0.65)), "plastic")
    hook = arc_strip((0, 0), 1.55, 1.13, (8, 298), 0, 0.25)
    hook = hook.rotate((0, 0, 0), (1, 0, 0), 90).translate(vector(0, -0.75, 21 + extension))
    add(model, "Hook plate", hook, "plate")
    for x in (-1.27, 1.02):
        add(model, f"Gearbox clamp side {x:g}", box_at((x, -1.0, 1.0), (0.25, 2, 2.2)), "plate")
    add(model, "Right angle gearbox packaging envelope", pin((2.3, 0), 1.25, 1, 2.25), "motor")
    add(model, "Pull-down line envelope", pin((0.24, 0.10), 3 / INCH, 2.0, z - 2), "rubber")
    return model


def flipped_gearbox(slide=0.0):
    if abs(slide) > 0.35:
        raise ValueError("Requested chain adjustment exceeds the plate slot")
    model = cq.Assembly(name="1C5 Sliding Flipped Gearbox")
    pitch_center = (14 + 64) / 40
    inputs = [(slide + sign * pitch_center, 2.65) for sign in (-1, 1)]
    compound, output = (slide, 2.65), (slide, 2.65 + (16 + 64) / 40)
    anchors = [(slide + sign * 2.9, 0) for sign in (-1, 1)]
    lands = [(*p, 1.26) for p in inputs] + [(*p, 0.8) for p in (compound, output)] + [(*p, 0.64) for p in anchors]
    common = [(*p, 1.125) for p in (compound, output)]
    for z in (-0.25, 1.125):
        plate = sheet(lands, z, WEB, common + [(*p, 1.25 if z < 0 else 2.52) for p in inputs])
        for x, y in anchors:
            slot = sheet([(x - 0.35, y, 0.098), (x + 0.35, y, 0.098)], z - 0.01, WEB + 0.02)
            plate = plate.cut(slot)
        add(model, f"Slotted plate z={z:g}", plate, "plate")
    add(model, "16 in mounting tube", tube((-8, 0), (8, 0), 0.56, width=1, height=1.1), "plate")
    for x in (-3.1, 2.6):
        add(model, f"Clamp pressure plate {x:g}", box_at((x, -0.55, -0.375), (0.5, 1.1, 0.125)), "plate")
    for i, point in enumerate(inputs, 1):
        add(model, f"Keyed motor {i} package", pin(point, 2.5, -2.5, 2.25), "motor")
        add(model, f"14T input gear {i} pitch envelope", ring(point, 14 / 20, 0.32, 0.15, 0.38), "gear")
    for label, point, teeth, z in [("First driven", compound, 64, 0.15), ("Compound pinion", compound, 16, 0.64),
                                  ("Output driven", output, 64, 0.64)]:
        add(model, f"{label} pitch envelope", ring(point, teeth / 20, 0.54, z, 0.38), "gear")
    for label, point in [("Compound", compound), ("Output", output)]:
        collar(model, label, point, (-0.25, 1.125))
        add(model, f"{label} shaft", make_shaft(point, 0, -0.38, 2.6 if label == "Output" else 1.52))
    add(model, "16T #25 output sprocket envelope", ring(output, 0.25 / math.sin(math.pi / 16), 0.54, 1.65, 0.29), "gear")
    return model


def direction_swap():
    model = cq.Assembly(name="1C6 Direction Swap")
    swap = [(-0.75, 0), (0.75, 0)]
    _, motor_center = belt_layout(36, 12, 65)
    _, roller_center = belt_layout(24, 24, 75)
    motor_axis = (swap[0][0], motor_center)
    rollers = [(p[0], -roller_center) for p in swap]
    axes = swap + rollers
    lands = [(*p, 0.78) for p in axes] + [(*motor_axis, 1.25)]
    plate_pair(model, lands, [(*p, 1.125) for p in axes] + [(*motor_axis, 1.25)], 1.25)
    gears = []
    corners = []
    for i, p in enumerate(swap, 1):
        gear = placed_gear("wcp-30t-aluminum-20dp", 30, 0 if i == 1 else 186)
        corners.append(hex_angle(gear))
        gears.append(fit(model, f"30T gear {i}", gear, p, 0, "gear"))
    check_overlap(*gears, "30T/30T direction swap")
    motor(model, "Direction swap", motor_axis, 0.625)
    loop(model, "65T input loop", swap[0], motor_axis, 36, 12, 65, 1.30, width=15 / INCH)
    for i, (a, b) in enumerate(zip(swap, rollers), 1):
        loop(model, f"75T transfer {i}", a, b, 24, 24, 75, 1.98)
        for name, p in [("Gear", a), ("Roller", b)]:
            collar(model, f"{name} {i}", p, (-0.875, 0.625))
            corner = corners[i - 1] if name == "Gear" else 0
            shaft = add(model, f"{name} shaft {i}", make_shaft(p, corner, -1.2, 2.22))
            if name == "Gear":
                check_overlap(shaft, gears[i - 1], f"30T gear {i} bore")
        fit(model, f"Flex wheel {i}", coaxial("wcp-2in-flex-30a", 2), b, -1.15, "rubber")
    return model


def centering_indexer(game_diameter=9.5):
    model = cq.Assembly(name="1C8 Centering Indexer")
    _, seam_center = belt_layout(24, 24, 175)
    gear_center = (30 + 30) / 40
    separation = math.sqrt(seam_center**2 - gear_center**2)
    compression = game_diameter - (separation - 6)
    if not 0 < compression < 1:
        raise ValueError("This belt and reversing gear pair do not give the practice game-piece gap")
    wheels = [(-separation / 2, 0), (separation / 2, 0)]
    _, step = belt_layout(24, 24, 70)
    rear = [(x, -step) for x, _ in wheels]
    transfer = (rear[1][0], rear[1][1] - gear_center)
    for i, (front, back) in enumerate(zip(wheels, rear), 1):
        x, _ = front
        add(model, f"2x1 frame rail {i}", tube((x, -3.5), (x, 3.5), -0.65, width=2, height=1), "plate")
        supports = [front, back] if i == 1 else [front, back, transfer]
        for z in (-0.13, 2.12):
            add(model, f"Indexer plate {i} z={z:g}", sheet([(*p, 0.85) for p in supports], z,
                      holes=[(*p, 1.125) for p in supports]), "plate")
        add(model, f"Drilled crush block {i}",
            box_at((x - 0.92, -3.4, -1.08), (1.84, 0.70, 0.86)).cut(pin((x, -3.1), 0.196, -1.14, 1.0)), "plastic")
        for p in (front, back):
            if p != rear[1]:
                add(model, f"Indexer {p} shaft", make_shaft(p, 0, -0.25, 3.6))
        fit(model, f"6 in omni wheel {i}", coaxial("rev-ion-6in-omni", 6), front, 3.15, "rubber")
        loop(model, f"70T roller belt {i}", front, back, 24, 24, 70, 0.95)
    loop(model, "175T cross-index belt", rear[0], transfer, 24, 24, 175, 0.35)
    gears = []
    for i, (p, heading) in enumerate([(transfer, 90), (rear[1], 276)], 1):
        gear = placed_gear("wcp-30t-aluminum-20dp", 30, heading)
        add(model, f"Index reversal shaft {i}", make_shaft(p, hex_angle(gear), -0.25, 2.45))
        gears.append(fit(model, f"30T reversing gear {i}", gear, p, 1.62, "gear"))
    check_overlap(*gears, "Indexer reversal mesh")
    _, motor_center = belt_layout(12, 48, 70)
    driver = (rear[0][0] - motor_center, rear[0][1])
    motor(model, "Indexer", driver, 0.05)
    loop(model, "Indexer motor input belt", driver, rear[0], 12, 48, 70, 0.63, draw_pulleys=False)
    pulley_envelope(model, "Indexer input drive pulley", driver, 12 * (5 / INCH) / math.tau, 0.63)
    pulley_envelope(model, "Indexer input 48T pulley", rear[0], 48 * (5 / INCH) / math.tau, 0.63)
    print(f"Centering indexer nominal ball compression: {compression:.3f} in")
    return model


BUILDERS = (flat_intake, dead_rollers, small_ball_shooter, telescoping_hook,
            flipped_gearbox, direction_swap, lambda: dead_rollers(True), centering_indexer)


if __name__ == "__main__":
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    for number, function in enumerate(BUILDERS, 1):
        if len(sys.argv) > 2 and int(sys.argv[2]) != number:
            continue
        model = function()
        write_step(model, output / f"{model.name}.step")
    if len(sys.argv) == 2:
        wider = flat_intake(14)
        extended = telescoping_hook(10)
        shifted = flipped_gearbox(0.3)
        for model, suffix in [(wider, "14 in span"), (extended, "10 in extension"), (shifted, "0.3 in adjustment")]:
            write_step(model, output / f"{model.name} - {suffix}.step")
