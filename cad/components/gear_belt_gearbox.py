"""Stage 1B Exercise 3 with configured gears, pulleys, and a solved belt layout."""
import math
import sys

import cadquery as cq

from .gearbox_demo import INCH, WEB, check_overlap, pattern_angle, placed_gear, ring, vector
from .load_step import load_component
from .mechanism_geometry import add, belt_layout, belt_length, belt_solid, sheet, tube, write_step
from .two_stage_gearbox import hex_angle, make_shaft, rotate_z

OUTPUT = (4.5, 2.0)
MOTOR_ANGLE = 3.1
DRIVE_PLANE = -0.60
BEARING_OD = 1.125
CLEARANCE = 0.196


def layout(belt_teeth):
    radii, distance = belt_layout(12, 36, belt_teeth)
    intermediate_x = 7.5 - 0.25 - radii[1]
    intermediate = (intermediate_x, OUTPUT[1] + math.sqrt(2**2 - (intermediate_x - OUTPUT[0])**2))
    motor = tuple(p + distance * f(MOTOR_ANGLE) for p, f in zip(intermediate, (math.cos, math.sin)))
    angle = math.radians(40)
    direction = (math.cos(angle), -math.sin(angle))
    normal = (-math.sin(angle), -math.cos(angle))
    end_x = 7.5 - 0.125 - abs(direction[1]) / 2
    end_y = motor[1] - (1.25 + 0.125 + 0.5 - normal[0] * (motor[0] - end_x)) / normal[1]
    slant_end = (end_x, end_y)
    slant_start = tuple(p - 7 * d for p, d in zip(slant_end, direction))
    return motor, intermediate, radii, distance, slant_start, slant_end


def build(belt_teeth=60):
    motor, intermediate, radii, distance, slant_start, slant_end = layout(belt_teeth)
    model = cq.Assembly(name=f"Stage 1B Exercise 3 - {belt_teeth}T Gear and Belt Gearbox")
    def placed(name, part, point, z, style="steel"):
        return add(model, name, part, style, cq.Location(vector(*point, z)))

    def vendor(key, name, point, z, style="steel"):
        return placed(name, load_component(key), point, z, style)

    lower = add(model, "8 in bottom box tube", tube((0, 0), (8, 0), -0.5,
                holes=[(0.25 + i * 0.5, CLEARANCE) for i in range(16)]), "plate")
    upright = add(model, "7 in right box tube", tube((8, 0.5), (8, 7.5), -0.5,
                  holes=[(0.25 + i * 0.5, CLEARANCE) for i in range(14)]), "plate")
    slant = add(model, "7 in slanted box tube", tube(slant_start, slant_end, -0.5), "plate")
    check_overlap(lower, upright, "Frame butt joint")
    check_overlap(slant, upright, "1/8 in frame gap")
    for name, z in [("Outer", 0), ("Inner", -1.125)]:
        gusset = [(6.75, 0), (7.25, 0), (8, 0.75), (8, 1.25)]
        add(model, f"{name} frame gusset",
            sheet([(*p, 0.26) for p in gusset], z, 0.125, [(*p, CLEARANCE) for p in gusset]), "plate")

    anchor = [(x, 0) for x in (3.75, 4.25, 4.75, 5.25)]
    tie = [(2.7, 1.1), (6.75, 3.45)]
    common = [(*p, CLEARANCE) for p in anchor + tie] + [(*p, BEARING_OD) for p in (OUTPUT, intermediate)]
    mounts = [tuple(x + sign * trig(MOTOR_ANGLE) for x, trig in zip(motor, (math.cos, math.sin))) for sign in (-1, 1)]
    lands = [(*p, 0.31) for p in anchor + tie] + [(*motor, 1.3), (*OUTPUT, 1.75), (*intermediate, 1.05)]
    outside = add(model, "6061 motor-side plate",
                  sheet(lands, 0, WEB, common + [(*motor, 1.5)] + [(*p, CLEARANCE) for p in mounts]), "plate")
    inside = add(model, "6061 opposite plate with motor cutout",
                 sheet(lands, -1.25, WEB, common + [(*motor, 2.60)]), "plate")
    for index, point in enumerate(tie, 1):
        add(model, f"Plate spacer {index}", ring(point, 0.375, CLEARANCE, -1, 1), "plate")
    for index, point in enumerate(anchor + tie, 1):
        vendor("10-32-shcs-200", f"Plate through screw {index}", point, WEB)
        vendor("10-32-locknut", f"Plate locknut {index}", point, -1.25)

    heading = math.degrees(math.atan2(OUTPUT[1] - intermediate[1], OUTPUT[0] - intermediate[0]))
    driver = placed_gear("wcp-20t-steel-20dp", 20, heading)
    driven = placed_gear("wcp-60t-pocketed-20dp", 60, heading + 180 + 3)
    driver_solid = placed("20T compound gear", driver, intermediate, DRIVE_PLANE)
    driven_solid = placed("60T output gear", driven, OUTPUT, DRIVE_PLANE, "gear")
    check_overlap(driver_solid, driven_solid, "20T/60T gear mesh")
    bearing = load_component("rounded-hex-flanged-bearing")
    for label, point, gear, gear_solid, start, end in [
        ("Compound", intermediate, driver, driver_solid, -1.313, 0.94),
        ("Output", OUTPUT, driven, driven_solid, -1.313, 4.687),
    ]:
        shaft = add(model, f"{label} rounded hex shaft", make_shaft(point, hex_angle(gear), start, end))
        out_bearing = placed(f"{label} outer bearing", bearing, point, 0)
        back = bearing.rotate((0, 0, 0), (1, 0, 0), 180)
        in_bearing = placed(f"{label} inner bearing", back, point, -1)
        check_overlap(outside, out_bearing, f"{label} outer seat")
        check_overlap(inside, in_bearing, f"{label} inner seat")
        for part in (gear_solid, out_bearing, in_bearing):
            check_overlap(shaft, part, f"{label} shaft bore")
        vendor("10-32-shaft-end-screw", f"{label} end retention", point, end)
        for index, (low, high) in enumerate(((-1, gear_solid.BoundingBox().zmin / INCH),
                                             (gear_solid.BoundingBox().zmax / INCH, 0)), 1):
            if high - low > 0.003:
                add(model, f"{label} axial spacer {index}", ring(point, 0.75, 0.543, low + 0.001, high - low - 0.002), "plastic")

    input_pulley = load_component("falcon-12t-htd5-9").rotate((0, 0, 0), (1, 0, 0), 90)
    pulley = load_component("hex-36t-htd5-9").rotate((0, 0, 0), (1, 0, 0), 90)
    pulley = rotate_z(pulley, math.degrees(hex_angle(driver) - hex_angle(pulley)))
    shoulder = 4.6375 / INCH
    belt_z = shoulder + 0.0625 - input_pulley.BoundingBox().zmin / INCH
    in_pulley = placed("12T HTD5 Falcon pulley", input_pulley, motor, belt_z)
    out_pulley = placed("36T HTD5 rounded hex pulley", pulley, intermediate, belt_z)
    for part in (in_pulley, out_pulley):
        check_overlap(outside, part, "Pulley-to-motor plate")
    check_overlap(outside, driven_solid, "Output gear-to-outer plate")
    belt = add(model, f"{belt_teeth}T HTD5 9 mm pitch-path envelope",
               belt_solid(motor, intermediate, radii, belt_z), "rubber")
    check_overlap(outside, belt, "Belt-to-motor plate")
    check_overlap(upright, belt, "Belt-to-upright")

    shaft, can = sorted(load_component("falcon-500-long").Solids(), key=lambda s: s.BoundingBox().xlen)
    body = placed("Falcon 500 can", rotate_z(can, math.degrees(MOTOR_ANGLE)), motor, 0, "motor")
    for candidate in (outside, inside, lower, slant):
        check_overlap(candidate, body, "Installed motor clearance")
    tooth = pattern_angle(shaft.translate((0, 0, -19)), 14, 3.5)
    hole = pattern_angle(input_pulley, 14, 3.5, through_opening=True)
    splined_shaft = placed("Falcon splined shaft", rotate_z(shaft, math.degrees(hole - tooth)), motor, 0)
    check_overlap(in_pulley, splined_shaft, "Falcon pulley spline")
    vendor("falcon-spacer-0625", "Falcon rear 1/16 in spacer", motor, shoulder + 0.03125, "plastic")
    front = belt_z + input_pulley.BoundingBox().zmax / INCH
    vendor("falcon-spacer-125", "Falcon front 1/8 in spacer", motor, front + 0.0625, "plastic")
    vendor("falcon-spacer-250", "Falcon front 1/4 in spacer", motor, front + 0.25, "plastic")
    vendor("8-32-bhcs-375", "Falcon shaft retention", motor, front + 0.375)
    for i, point in enumerate(mounts, 1):
        vendor("10-32-bhcs-050", f"Motor screw {i}", point, WEB)

    pitch_length_mm = belt_length(*radii, distance) * INCH
    if not math.isclose(pitch_length_mm, belt_teeth * 5, abs_tol=1e-7):
        raise ValueError("Belt pitch length did not close")
    print(f"{belt_teeth}T: {distance:.4f} in belt centers; {pitch_length_mm:.1f} mm pitch length; belt plane {belt_z:.4f} in")
    return model


if __name__ == "__main__":
    write_step(build(), sys.argv[1])
    edited = layout(65)
    if edited[3] <= layout(60)[3] or not math.isclose(belt_length(*edited[2], edited[3]) * INCH, 325, abs_tol=1e-7):
        raise ValueError("Belt layout edit failed")
    print("65T layout edit: 325 mm pitch closure")
