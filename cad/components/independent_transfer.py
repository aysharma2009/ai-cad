"""Independent exercise: design a compact roller transfer from a short brief."""
import sys

import cadquery as cq

from .gearbox_demo import INCH, check_overlap
from .mechanism_geometry import add, belt_layout, write_step
from .practice_mechanisms import coaxial, collar, fit, loop, motor, plate_pair, vertical_stock
from .two_stage_gearbox import make_shaft


def build():
    model = cq.Assembly(name="Independent Compact Roller Transfer")
    span = 8.75
    _, spacing = belt_layout(24, 24, 45)
    _, input_spacing = belt_layout(12, 30, 60)
    inlet, outlet, drive = (0, 1.5), (spacing, 1.5), (-input_spacing, 1.5)
    rails = [(-1.2, 0.5), (spacing + 0.7, 0.5)]
    lands = [(*p, 0.76) for p in (inlet, outlet)] + [(*drive, 1.28)] + [(*p, 0.5) for p in rails]
    holes = [(*p, 1.125) for p in (inlet, outlet)] + [(*drive, 1.25)] + [(*p, 0.196) for p in rails]
    plates = plate_pair(model, lands, holes, span)
    wheel = coaxial("wcp-2in-flex-30a", 2)
    for i, point in enumerate((inlet, outlet), 1):
        collar(model, f"Roller {i}", point, (-span / 2 - 0.25, span / 2))
        add(model, f"Roller {i} shaft", make_shaft(point, 0, -span / 2 - 0.85, span / 2 + 0.96))
        for j, offset in enumerate((-2.8, -0.93, 0.93, 2.8), 1):
            fit(model, f"Roller {i} wheel {j}", wheel, point, offset, "rubber")
    for i, point in enumerate(rails, 1):
        rail = add(model, f"Cross tube {i}", vertical_stock(point, 1, 0.0625, -span / 2, span), "plate")
        for plate in plates:
            check_overlap(rail, plate, f"Cross tube {i} seating")
    motor(model, "Compact feeder", drive, span / 2)
    for key, label, p, diameter in [
        ("falcon-12t-htd5-9", "12T input pulley", drive, 0.906),
        ("hex-30t-htd5-9", "30T driven pulley", inlet, 2.0),
    ]:
        fit(model, label, coaxial(key, diameter), p, span / 2 + 0.62, "gear")
    loop(model, "60T powered loop", drive, inlet, 12, 30, 60, span / 2 + 0.62, draw_pulleys=False)
    loop(model, "45T transfer loop", inlet, outlet, 24, 24, 45, -span / 2 - 0.65)
    bounds = model.toCompound().BoundingBox()
    envelope = tuple(d / INCH for d in (bounds.xlen, bounds.ylen, bounds.zlen))
    if any(actual > limit for actual, limit in zip(envelope, (10, 4.5, 12))):
        raise ValueError(f"Feeder exceeded the stated package: {envelope}")
    print(f"Independent package in inches: {envelope[0]:.3f} x {envelope[1]:.3f} x {envelope[2]:.3f}")
    return model


if __name__ == "__main__":
    write_step(build(), sys.argv[1])
