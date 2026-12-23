"""Stage 2 layout-driven models and reproducible fit/motion checks."""
import math
import sys
from pathlib import Path

import cadquery as cq

from .gearbox_demo import INCH, check_overlap, pin, ring, vector
from .mechanism_geometry import add, belt_layout, belt_solid, box_at, sheet, tube, write_step
from .practice_mechanisms import arc_strip, collar, coaxial, fit, loop, motor, plate_pair, vertical_stock
from .two_stage_gearbox import make_shaft


def shot_speed(distance, rise, angle):
    """Ideal ball exit speed in in/s for the specified point and direction."""
    theta = math.radians(angle)
    rise_available = distance * math.tan(theta) - rise
    if rise_available <= 0:
        raise ValueError("Exit angle cannot reach the target at any finite speed")
    return math.sqrt(386.09 * distance**2 / (2 * math.cos(theta)**2 * rise_available))


def shooter(ball_diameter=7):
    model = cq.Assembly(name="2A Basic Shooter")
    flywheel = (1.5, 8)
    feeder = (-4.5, 4.25)
    span, compression = 8, 0.5
    hood_inner = 2 + ball_diameter - compression
    _, dist = belt_layout(24, 32, 85)
    inputs = [(flywheel[0] - dist, flywheel[1])]
    _, feeder_dist = belt_layout(12, 24, 65)
    inputs.append((feeder[0] - feeder_dist, feeder[1]))
    supports = [(-6.5, 1.8), (4, 1.8)]
    hood_rollers = []
    for angle in (64, 100):
        hood_rollers.append(tuple(p + (hood_inner + 1) * f(math.radians(angle))
                                  for p, f in zip(flywheel, (math.cos, math.sin))))
    lands = [(*p, 0.85) for p in [flywheel, feeder] + hood_rollers + supports] + [(*p, 1.25) for p in inputs]
    holes = [(*p, 1.125) for p in [flywheel, feeder] + hood_rollers] + [(*p, 1.25) for p in inputs] + [(*p, 0.196) for p in supports]
    plate_pair(model, lands, holes, span)
    for i, point in enumerate(supports, 1):
        add(model, f"Cross brace {i}", vertical_stock(point, 1, 0.0625, -span / 2, span), "plate")
    add(model, "Bent hood segment", arc_strip(flywheel, hood_inner + 0.125, hood_inner,
        (105, 172), -span / 2, span), "plastic")
    for name, at, key, diameter, offsets in [
        ("Flywheel", flywheel, "am-4in-stealth-35a", 4, (-2, 2)),
        ("Feeder", feeder, "wcp-2in-flex-30a", 2, (-2.2, 0, 2.2)),
        *[(f"Hood Roller {i}", p, "wcp-2in-flex-30a", 2, (-2, 2)) for i, p in enumerate(hood_rollers, 1)],
    ]:
        collar(model, name, at, (-span / 2 - 0.25, span / 2))
        add(model, f"{name} shaft", make_shaft(at, 0, -span / 2 - 0.4, span / 2 + 1.35))
        wheel = coaxial(key, diameter)
        for i, z in enumerate(offsets, 1):
            fit(model, f"{name} wheel {i}", wheel, at, z, "rubber")
    for z in (-2.8, 2.8):
        add(model, f"Flywheel inertia disc at {z:g}", ring(flywheel, 4, 0.54, z - 0.15, 0.30), "gear")
    for i, (at, target, a, b, t) in enumerate(zip(inputs, (flywheel, feeder), (24, 12), (32, 24), (85, 65)), 1):
        motor(model, f"Shooter drive {i}", at, span / 2)
        loop(model, f"Shooter drive belt {i}", at, target, a, b, t, span / 2 + 0.62)
    print(f"2A ideal practice trajectory: {shot_speed(135, 64, 50) / 12:.2f} ft/s at 50 degrees")
    return model


def chain_layout(driver_teeth, driven_teeth, links, pitch=0.25):
    if links % 2:
        raise ValueError("This layout assumes an even-pitch chain loop")
    half_sum = (driver_teeth + driven_teeth) / 2
    difference = (driven_teeth - driver_teeth) / math.tau
    available = links - half_sum
    center_pitches = (available + math.sqrt(available**2 - 8 * difference**2)) / 4
    return ([pitch / (2 * math.sin(math.pi / n)) for n in (driver_teeth, driven_teeth)], center_pitches * pitch)


def pivot_arm(angle=20):
    base = cq.Assembly(name="Static crossbar and chain drive")
    arm = cq.Assembly(name="Rotating arm")
    model = cq.Assembly(name="2B Dead Axle Pivot")
    pivot = (1, 5)
    sprockets, center = chain_layout(12, 48, 80)
    drive = (pivot[0] - center, pivot[1])
    add(base, "Mounting crossbar", vertical_stock((-2, 1.65), 2, 0.125, -5.8, 11.6), "plate")
    for z in (-4.5, 4.25):
        add(base, f"Double-shear support plate z={z:g}",
            sheet([(*pivot, 0.90), (-2, 1.65, 1.05), (*drive, 0.8)], z,
                  holes=[(*pivot, 0.875), (*drive, 0.54)]), "plate")
    add(base, "Stationary 7/8 in axle", ring(pivot, 0.875, 0.62, -4.5, 9))
    add(base, "MAXPlanetary and motor package", pin(drive, 2.5, -4.25, 4.5), "motor")
    add(base, "12T #25 sprocket envelope", ring(drive, 2 * sprockets[0] - 0.08, 0.54, 4.75, 0.25), "gear")
    add(base, "80-link #25 chain path", belt_solid(drive, pivot, sprockets, 4.875, 0.25, 0.10), "rubber")
    add(base, "Inline tensioner envelope", box_at(((drive[0] + pivot[0]) / 2 - 0.45, 5.60, 4.72), (0.9, 0.22, 0.31)))
    beam = tube(pivot, (pivot[0] + 11, pivot[1]), 0, width=1.25, height=2)
    beam = beam.cut(pin(pivot, 1.01, -1.1, 2.2))
    add(arm, "Arm tube", beam, "plate")
    add(arm, "Pivot sleeve", ring(pivot, 1.125, 0.875, -1.125, 2.25))
    add(arm, "48T #25 driven sprocket envelope", ring(pivot, 2 * sprockets[1] - 0.08, 0.875, 4.75, 0.25), "gear")
    arm_angle = cq.Location(vector(*pivot), cq.Vector(0, 0, 1), angle) * cq.Location(vector(-pivot[0], -pivot[1], 0))
    if not 0 <= angle <= 70:
        raise ValueError("Arm travel is outside the local practice limits")
    model.add(base)
    model.add(arm, loc=arm_angle)
    print(f"2B estimated nominal chain centers: {center:.3f} in")
    return model


def slapdown(angle=-27):
    model = cq.Assembly(name="2C Slapdown Intake")
    base = cq.Assembly(name="Fixed frame and pivot")
    moving = cq.Assembly(name="Intake roller arm")
    pivot = (-1.8, 8.35)
    for z in (-10, 9.75):
        add(base, f"Pivot support at z={z:g}", sheet([(*pivot, 0.8), (-2, 2.2, 0.7), (-7, 2.4, 0.7)], z,
                  holes=[(*pivot, 1.125), (-7, 2.4, 0.196)]), "plate")
    add(base, "Frame nose tube", vertical_stock((-1.5, 2.15), 2, 0.125, -12, 24), "plate")
    bumper = add(base, "Bumper envelope", box_at((-0.1, 0.75, -13), (3.1, 4.2, 26)), "plastic")
    add(base, "Stationary pivot sleeve", ring(pivot, 1.125, 0.625, -10, 20))
    add(base, "Independent roller drive shaft through pivot", pin(pivot, 0.50, -10.4, 20.8))
    motor(base, "Pivot power envelope", (-6.6, 5.3), 10)
    _, nominal = belt_layout(24, 24, 50)
    intervals = nominal - 0.02
    roller_axes = [(pivot[0] + 8.35 + i * intervals, pivot[1]) for i in range(3)]
    lands = [(*pivot, 0.81)] + [(*p, 0.64) for p in roller_axes]
    arms = []
    for z in (-9.5, 9.25):
        arms.append(add(moving, f"Polycarbonate impact arm z={z:g}", sheet(lands, z, holes=[(*pivot, 1.125)]
            + [(*p, 0.196) for p in roller_axes]), "plastic"))
    for i, p in enumerate(roller_axes, 1):
        add(moving, f"Fixed roller axle {i}", pin(p, 0.19, -9.5, 19))
        add(moving, f"Driven roller shell {i}", ring(p, 2, 1.70, -9.1, 18.2), "rubber")
    for i, (p, q) in enumerate(zip(roller_axes, roller_axes[1:]), 1):
        loop(moving, f"50T roller transfer {i}", p, q, 24, 24, 50, 9.90 - (i - 1) * 19.8, slack=0.02)
    radii = [24 * (5 / INCH) / math.tau] * 2
    add(moving, "Concentric shaft to first roller belt envelope", belt_solid(pivot, roller_axes[0], radii, 10.42), "rubber")
    pose = cq.Location(vector(*pivot), cq.Vector(0, 0, 1), angle) * cq.Location(vector(-pivot[0], -pivot[1]))
    for arm in arms:
        check_overlap(arm.moved(pose), bumper, f"Intake arm and bumper at {angle:g} degrees")
    for i, p in enumerate(roller_axes, 1):
        shell = ring(p, 2, 1.70, -9.1, 18.2).moved(pose)
        if shell.BoundingBox().zlen <= 0 or shell.BoundingBox().ymin / INCH < -0.005:
            raise ValueError(f"Roller {i} intrudes into the floor")
        check_overlap(shell, bumper, f"Roller {i} and bumper at {angle:g} degrees")
    model.add(base)
    model.add(moving, loc=pose)
    return model


def upright_cylinder(x, y, start, end, diameter):
    if end <= start:
        raise ValueError("Elevator cable path lost a straight segment")
    return pin((x, y), diameter, start, end - start)


def elevator(lift=0):
    if not 0 <= lift <= 16:
        raise ValueError("Lift exceeds local slide limits")
    model = cq.Assembly(name="2D Cascade Elevator")
    for name, width, thickness, plane_y, start, length in [
        ("Base", 16, 2, 0, 0, 30),
        ("First", 11.5, 2, 0, lift + 1, 28),
        ("Carriage", 8, 1, 0, 2 * lift + 5, 10),
    ]:
        group = cq.Assembly(name=name)
        for sign in (-1, 1):
            add(group, f"{name} upright {sign}", vertical_stock((width * sign / 2, plane_y),
                thickness, 0.0625, start, length), "plate")
        add(group, f"{name} lower crossmember", tube((-width/2 + thickness/2, plane_y),
            (width/2 - thickness/2, plane_y), start + 0.5, width=1, height=1), "plate")
        model.add(group)
    for sign in (-1, 1):
        for label, x, z in [("Base top", 6.875, 27.2), ("Lower moving", 6.875, 3 + lift), ("Carriage", 4.625, 7.2 + 2 * lift)]:
            add(model, f"{label} guide block {sign}", box_at((sign * x - 0.30, -0.6, z),
                (0.60, 1.20, 1.4)), "plastic")
    # A 1:1 pair of relative slider motions gives twice base-relative carriage travel.
    top, bottom = 28 + lift, 4 + lift
    carriage_low, carriage_high = 8 + 2 * lift, 12 + 2 * lift
    rise_legs = (top - 3) + (top - carriage_low)
    return_legs = (27 - bottom) + (carriage_high - bottom)
    if not math.isclose(rise_legs, 45, abs_tol=1e-9) or not math.isclose(return_legs, 31, abs_tol=1e-9):
        raise ValueError("Cascade cable length is not conserved")
    for label, p, legs, sense in [
        ("Lift", (-5.0, -1.25), ((3, top), (carriage_low, top)), 1),
        ("Return", (5.0, -1.25), ((bottom, 27), (bottom, carriage_high)), -1),
    ]:
        radius = 0.625
        z_mid = top if sense > 0 else bottom
        for i, ((z0, z1), sign) in enumerate(zip(legs, (-1, 1)), 1):
            add(model, f"{label} cable leg {i}", upright_cylinder(p[0] + sign * radius, p[1], z0, z1, 0.09), "rubber")
        arc = arc_strip((p[0], z_mid), radius + 0.045, radius - 0.045,
                        (0, 180) if sense > 0 else (180, 360), -0.045, 0.09)
        arc = arc.rotate((0, 0, 0), (1, 0, 0), 90).translate(vector(0, p[1], 0))
        add(model, f"{label} cable wrap", arc, "rubber")
        sheave = ring((p[0], z_mid), 2 * radius, 0.375, -0.20, 0.4)
        add(model, f"{label} sheave", sheave.rotate((0, 0, 0), (1, 0, 0), 90).translate(vector(0, p[1], 0)), "gear")
    add(model, "Cable clamp packaging on base", box_at((-1.2, -0.8, 26.2), (2.4, 1.6, 0.9)), "plate")
    add(model, "Lift chain comb attachment on moving stage", box_at((-0.36, 1.15, 3.4 + lift), (0.72, 0.63, 1.8)), "plate")
    for x in (-2.5, 2.5):
        can = pin((x, 3.35), 2.5, -3.6, 4.8).rotate((0, 0, 0), (1, 0, 0), 90)
        add(model, f"MAXPlanetary drive envelope at x={x:g}", can, "motor")
    for i, z in enumerate((2.3, 27.2), 1):
        sprocket = ring((0, z), 1.40, 0.50, -0.22, 0.44)
        add(model, f"Primary chain sprocket {i}", sprocket.rotate((0, 0, 0), (1, 0, 0), 90).translate(vector(0, 1.8, 0)), "gear")
    chain = belt_solid((0, 2.3), (0, 27.2), (0.70, 0.70), 0, 0.22, 0.11)
    add(model, "Primary chain pitch envelope", chain.rotate((0, 0, 0), (1, 0, 0), 90).translate(vector(0, 1.8, 0)), "rubber")
    print(f"2D lift {lift:g} in, carriage {2 * lift:g} in; cable straight runs {rise_legs:g}/{return_legs:g} in")
    return model


if __name__ == "__main__":
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    projects = [
        ("2A Basic Shooter", shooter), ("2A Different Ball Layout", lambda: shooter(6.75)),
        ("2B Dead Axle Pivot", pivot_arm), ("2B Pivot At Limit", lambda: pivot_arm(70)),
        ("2C Slapdown Deployed", slapdown), ("2C Slapdown Stowed", lambda: slapdown(105)),
        ("2D Cascade Retracted", elevator), ("2D Cascade Mid Travel", lambda: elevator(8)),
        ("2D Cascade Extended", lambda: elevator(16)),
    ]
    for name, build in projects:
        if len(sys.argv) > 2 and not name.startswith(sys.argv[2]):
            continue
        write_step(build(), output / f"{name}.step")
