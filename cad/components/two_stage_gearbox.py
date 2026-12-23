"""Stage 1B Exercise 2 with versioned FRCDesignLib parts."""

import math
import sys
from pathlib import Path

import cadquery as cq

from .gearbox_demo import (
    CLEARANCE, FALCON_SHAFT_SHOULDER_MM, INCH, SHAFT, TAU, WEB,
    check_overlap, hull_wire, pattern_angle, pin, placed_gear, ring, vector,
)
from .load_step import load_component

GAP = 1.125
FRONT = WEB + GAP
MID = (0.0, 0.0)
OUT = (0.0, -(20 + 50) / 40)
INPUTS = [(sign * (12 + 50) / 40, 0.0) for sign in (-1, 1)]
TIES = [(-2.45, 0.95), (2.45, 0.95), (-1.65, -1.85), (1.65, -1.85)]
MOTOR_HOLES = [[(x, -1.0), (x, 1.0)] for x, _ in INPUTS]
SPACER_KEYS = ("output-hex-spacer-500", "output-hex-spacer-125", "output-hex-spacer-0625")
PALETTE = {
    "plate": cq.Color(0.38, 0.60, 0.77),
    "gear": cq.Color(0.91, 0.64, 0.25),
    "steel": cq.Color(0.58, 0.61, 0.66),
    "motor": cq.Color(0.22, 0.26, 0.33),
    "polymer": cq.Color(0.87, 0.85, 0.75),
}


def height(shape):
    return shape.BoundingBox().zlen / INCH


def at_rear_face(shape, point, z):
    return cq.Location(vector(*point, z - shape.BoundingBox().zmin / INCH))


def stock_sheet(lands, thickness=WEB):
    return cq.Solid.extrudeLinear(hull_wire(lands), [], vector(0, 0, thickness))


def make_plate():
    radial = [(*point, 0.36) for point in TIES]
    lands = radial + [(*point, 1.25) for point in INPUTS] + [(*MID, 0.85), (*OUT, 0.85)]
    holes = [(point, CLEARANCE) for point in TIES + sum(MOTOR_HOLES, [])]
    holes += [(MID, 1.125), (OUT, 1.125)] + [(point, 1.25) for point in INPUTS]
    full_plate = stock_sheet(lands).cut(*(pin(point, diameter, -0.001, WEB + 0.002)
                                         for point, diameter in holes)).clean()
    rib_cells = [[(sign * 1.05, -0.96), (sign * 1.05, -1.54)] for sign in (-1, 1)]
    pockets = []
    for cell in rib_cells:
        expanded = stock_sheet([(*point, 0.16 + 0.15) for point in cell])
        if expanded.cut(full_plate).Volume() > 0.05:
            raise ValueError("A lightening cut leaves less than 0.15 in of material to an edge or hole")
        pockets.append(stock_sheet([(*point, 0.16) for point in cell]))
    lightened = full_plate.cut(*pockets).clean()
    return lightened, (full_plate.Volume() - lightened.Volume()) / INCH**3


def rotate_z(shape, degrees):
    return shape.rotate((0, 0, 0), (0, 0, 1), degrees)


def hex_angle(shape):
    return pattern_angle(shape, 6, 6.6, through_opening=True)


def make_shaft(point, angle, start, end):
    circumradius = 0.499 * INCH / math.sqrt(3)
    vertices = [(circumradius * math.cos(angle + i * TAU / 6),
                 circumradius * math.sin(angle + i * TAU / 6)) for i in range(6)]
    stock = cq.Workplane("XY", origin=(0, 0, start * INCH)).polyline(vertices).close().extrude((end - start) * INCH)
    shaft = stock.val().translate(vector(*point)).intersect(pin(point, SHAFT, start, end - start))
    return shaft.cut(pin(point, 0.191, end - 0.51, 0.52), pin(point, 0.191, start - 0.01, 0.52))


def phase_gears():
    first = placed_gear("wcp-50t-pocketed-20dp", 50, 0)
    middle_angle = hex_angle(first)
    driver = placed_gear("wcp-20t-steel-20dp", 20, 0)
    driver = rotate_z(driver, math.degrees(middle_angle - hex_angle(driver)))
    driver_tooth = math.degrees(pattern_angle(driver, 20, 12.7))
    mesh_phase = (-90 - driver_tooth) * 20
    output_tooth = 90 - ((180 - mesh_phase) % 360) / 50
    output = placed_gear("wcp-50t-pocketed-20dp", 50, output_tooth)
    return first, driver, output


def build():
    model = cq.Assembly(name="Stage 1B Exercise 2 Compound Gearbox")

    def add(name, shape, style="steel", loc=None):
        if len(shape.Solids()) != 1 or not shape.isValid() or shape.Volume() <= 0:
            raise ValueError(f"{name}: expected one valid solid")
        model.add(shape, name=name, color=PALETTE[style], loc=loc)
        return shape.moved(loc) if loc is not None else shape

    def insert(key, name, point, z, style="steel"):
        return add(name, load_component(key), style, cq.Location(vector(*point, z)))

    first, driver, output_gear = phase_gears()
    # Seat the compound pair from the rear bearing and give each mesh its own plane.
    spacer_width = height(load_component("output-hex-spacer-0625"))
    first_rear = WEB + spacer_width
    second_rear = first_rear + height(first) + spacer_width
    # A 1/2 in plus a 1/8 in purchased spacer sets the rear output face.
    output_rear = WEB + sum(height(load_component(key)) for key in SPACER_KEYS[:2])
    second_front = second_rear + height(driver)
    output_front = output_rear + height(output_gear)
    if min(first_rear, output_rear) < WEB or max(second_front, output_front) > FRONT + 1e-6:
        raise ValueError("Configured gear stack does not fit between the plates")
    face_overlap = min(second_front, output_front) - max(second_rear, output_rear)
    if face_overlap < 0.95 * min(height(driver), height(output_gear)):
        raise ValueError("The second-stage gears do not share enough of their face width")

    plate, removed = make_plate()
    rear_plate = add("6061 gearbox plate - motor side", plate, "plate")
    front_plate = add("6061 gearbox plate - outer side", plate, "plate", cq.Location(vector(0, 0, FRONT)))
    for i, point in enumerate(TIES, 1):
        add(f"1.125 in frame standoff {i}", ring(point, 0.375, CLEARANCE, WEB, GAP), "plate")
        bolt = insert("10-32-shcs-200", f"#10-32 x 2 in tie screw {i}", point, FRONT + WEB)
        insert("10-32-locknut", f"#10-32 locknut {i}", point, 0)
        check_overlap(rear_plate, bolt, f"Tie screw {i} rear hole")
        check_overlap(front_plate, bolt, f"Tie screw {i} front hole")

    first_solid = add("50T first-stage driven gear", first, "gear", at_rear_face(first, MID, first_rear))
    driver_solid = add("20T compound shaft pinion", driver, loc=at_rear_face(driver, MID, second_rear))
    output_solid = add("50T output gear", output_gear, "gear", at_rear_face(output_gear, OUT, output_rear))
    check_overlap(driver_solid, output_solid, "Second-stage gear mesh")
    for gear in (first_solid, driver_solid, output_solid):
        check_overlap(gear, rear_plate, "Gear-to-motor-side plate")
        check_overlap(gear, front_plate, "Gear-to-outer-side plate")

    bearing = load_component("rounded-hex-flanged-bearing")
    rear = bearing.rotate((0, 0, 0), (1, 0, 0), 180)
    for label, point, gear, low, high, start, length in [
        ("Compound", MID, first, first_rear, second_front, -0.0625, 1.75),
        ("Output", OUT, output_gear, output_rear, output_front, -0.125, 5),
    ]:
        corner = hex_angle(gear)
        shaft = add(f"{label} {length:g} in rounded hex shaft", make_shaft(point, corner, start, start + length))
        near_bearing = add(f"{label} rear bearing", rear, loc=cq.Location(vector(*point, WEB)))
        far_bearing = add(f"{label} front bearing", bearing, loc=cq.Location(vector(*point, FRONT)))
        for name, component, plate_side in [("rear", near_bearing, rear_plate), ("front", far_bearing, front_plate)]:
            check_overlap(plate_side, component, f"{label} {name} bearing seat")
            check_overlap(component, shaft, f"{label} {name} bearing bore")
        rotating = [first_solid, driver_solid] if point == MID else [output_solid]
        for component in rotating:
            check_overlap(component, shaft, f"{label} gear bore")
        end_screw = insert("10-32-shaft-end-screw", f"{label} outer retention screw", point, start + length)
        check_overlap(shaft, end_screw, f"{label} end screw")
        if point == OUT:
            back_screw = load_component("10-32-shaft-end-screw").rotate((0, 0, 0), (1, 0, 0), 180)
            placed = add("Output rear retention screw", back_screw, loc=cq.Location(vector(*point, start)))
            check_overlap(shaft, placed, "Output rear end screw")

        shelf = [("Rear", WEB, low), ("Front", high, FRONT)]
        if point == MID:
            shelf.append(("Between gears", first_rear + height(first), second_rear))
        for position, z, end in shelf:
            index = 0
            for key in SPACER_KEYS:
                spacer = load_component(key)
                width = height(spacer)
                shim_corner = hex_angle(spacer.translate((0, 0, -spacer.BoundingBox().center.z)))
                spacer = rotate_z(spacer, math.degrees(corner - shim_corner))
                while z + width <= end + 1e-6:
                    index += 1
                    placed = add(f"{label} {position} spacer {index}", spacer, "polymer",
                                 at_rear_face(spacer, point, z))
                    check_overlap(shaft, placed, f"{label} {position} spacer bore")
                    for component in rotating:
                        check_overlap(component, placed, f"{label} {position} spacer face")
                    z += width
            remaining = end - z
            if remaining > 0.01:
                raise ValueError(f"{label} {position.lower()} stack leaves {remaining:.4f} in nominal clearance")
            print(f"{label} {position.lower()} spacer stack residual: {max(0, remaining):.4f} in")

    shaft, can = sorted(load_component("falcon-500-long").Solids(), key=lambda solid: solid.BoundingBox().xlen)
    motor_tooth = pattern_angle(shaft.translate((0, 0, -19)), 14, 3.5)
    for i, point in enumerate(INPUTS, 1):
        pinion = placed_gear("wcp-12t-falcon-pinion-20dp", 12, (0 if i == 1 else 180) + 15)
        bore = pattern_angle(pinion, 14, 3.5, through_opening=True)
        body = add(f"Falcon {i} motor body", rotate_z(can, 90), "motor", cq.Location(vector(*point)))
        motor_shaft = add(f"Falcon {i} splined shaft", rotate_z(shaft, math.degrees(bore - motor_tooth)),
                          loc=cq.Location(vector(*point)))
        check_overlap(rear_plate, body, f"Falcon {i} boss")
        z = FALCON_SHAFT_SHOULDER_MM / INCH
        for key in ("falcon-spacer-0625", "falcon-spacer-125"):
            spacer = load_component(key)
            placed = add(f"Falcon {i} {key}", spacer, "polymer", at_rear_face(spacer, point, z))
            check_overlap(motor_shaft, placed, f"Falcon {i} rear spacer bore")
            z += height(spacer)
        placed_pinion = add(f"Falcon {i} 12T pinion", pinion, loc=at_rear_face(pinion, point, z))
        check_overlap(placed_pinion, motor_shaft, f"Falcon {i} spline")
        check_overlap(placed_pinion, first_solid, f"First-stage mesh {i}")
        check_overlap(placed_pinion, rear_plate, "Pinion-to-motor-side plate")
        check_overlap(placed_pinion, front_plate, "Pinion-to-outer-side plate")
        z += height(pinion)
        outer_spacer = load_component("falcon-spacer-250")
        placed_spacer = add(f"Falcon {i} front spacer", outer_spacer, "polymer", at_rear_face(outer_spacer, point, z))
        check_overlap(motor_shaft, placed_spacer, f"Falcon {i} front spacer bore")
        insert("8-32-bhcs-375", f"Falcon {i} shaft retention screw", point, z + height(outer_spacer))
        for j, hole in enumerate(MOTOR_HOLES[i - 1], 1):
            fastener = insert("10-32-bhcs-050", f"Falcon {i} mounting screw {j}", hole, WEB)
            check_overlap(fastener, rear_plate, f"Falcon {i} screw {j} clearance")

    print(f"Stage centers: {math.dist(MID, INPUTS[0]):.3f} and {math.dist(MID, OUT):.3f} in")
    print(f"Reduction: {50 / 12 * 50 / 20:.4f}:1, same output direction")
    print(f"Second-stage axial face overlap: {face_overlap:.4f} in")
    print(f"Volume removed per plate: {removed:.4f} in^3")
    return model


if __name__ == "__main__":
    target = Path(sys.argv[1])
    assembly = build()
    assembly.export(str(target))
    solids = cq.importers.importStep(str(target)).solids().vals()
    if len(solids) != len(assembly.children) or any(not solid.isValid() for solid in solids):
        raise ValueError("STEP round trip changed the count or validity of the solids")
    print(f"Verified {len(solids)} STEP solids: {target}")
