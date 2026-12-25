"""STEP origin XY in inches, angle counterclockwise in degrees, drills in mm."""
import json
from pathlib import Path
from math import radians, sin, cos
from shapely import Polygon

ROOT = Path(__file__).parent
PARTS = json.loads((ROOT / "catalog.json").read_text())


def place(key, x, y, angle=0, drill_mm=None):
    part = PARTS[key]
    c, s = cos(radians(angle)), sin(radians(angle))

    def xy(u, v):
        return x+(c*u-s*v)/25.4, y+(s*u+c*v)/25.4

    a,b,_,d,e,_ = part["bounds"]
    pad = Polygon([xy(a,b), xy(a,e), xy(d,e), xy(d,b)])
    holes = []
    if drill_mm is not None:
        if not part["centers"] or drill_mm <= 0:
            raise ValueError(f"Check hardware and pattern for {key}")
        holes = [(*xy(*pt),drill_mm/25.4) for pt in part["centers"]]
    return pad, holes
