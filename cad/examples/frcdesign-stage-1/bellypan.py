"""Configurable planar layout. Inches except equipment drill diameters (mm)."""
import json
import sys
from pathlib import Path
from math import atan2, ceil, cos, sin, sqrt, tan, pi
from shapely import Polygon, Point, box, union_all

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"components"/"electronics"))
from mounts import place


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Profile:
    """Exact start/mid/end arcs for STEP and sampled outlines for planar checks."""
    def __init__(self, polygon, radius, outer=False):
        ring = polygon.simplify(1e-8).exterior
        pts = [complex(*xy) for xy in list(ring.coords)[:-1]]
        if ring.is_ccw != outer:
            pts.reverse()
        arcs, samples, trims = [], [], []
        for i,b in enumerate(pts):
            u,v = b-pts[i-1], pts[(i+1)%len(pts)]-b
            u,v = u/abs(u),v/abs(v)
            turn = atan2((v/u).imag,(v/u).real)
            t = radius*abs(tan(turn/2))
            trims.append(t)
            start = b-u*t
            center = start + 1j*u*radius*(1 if turn>0 else -1)
            def arc(f):
                return center+(start-center)*complex(cos(turn*f),sin(turn*f))
            arcs.append((start,arc(.5),b+v*t))
            samples.extend(arc(j/48) for j in range(49))
        require(all(abs(p-pts[i-1]) > trims[i]+trims[i-1]+1e-5
                    for i,p in enumerate(pts)), "Fillets overlap. Increase feature size.")
        self.arcs = arcs
        self.shape = Polygon([(p.real,p.imag) for p in samples])
        require(self.shape.is_valid, "Invalid rounded profile")


def settings(path=HERE/"pan.json"):
    return json.loads(Path(path).read_text())


def tube_holes(c, bounds):
    """Yield tube, distance from its local start, X, Y, diameter in inches."""
    f = c["frame"]
    l,b,r,t = bounds
    rail, dia = f["rail_width"], c["frame_drill"]
    edge = dia/2+c["min_web"]
    require(rail/2>=edge and dia>0,"Frame drill too large for rail")
    pat = f.get("rail_pattern")
    if "rail_hole_y" in f:
        # Legacy side-only patterns, including explicit empty lists.
        for name,x in (("left",l+rail/2),("right",r-rail/2)):
            for y in f["rail_hole_y"]:
                yield name,y-b,x,y,dia
    elif pat:
        require(not f["custom_outline"],"Use measured holes for custom perimeter rails")
        k = pat["end_reserve"]
        first,grid,stride = pat["first"],pat["grid"],pat["every"]
        margin = pat["end_clearance"]
        require(grid>0 and isinstance(stride,int) and stride>0 and first>=0 and
                k>=0 and margin>=edge,"Invalid rail hole settings")
        # Match the rotated start points in drivebase_subsystems.structure.
        for name,x,y,u,v,length in (
            ("top",l+k,t-rail/2,1,0,r-l-2*k),
            ("left",l+rail/2,b+k,0,1,t-b-2*k),
            ("bottom",r-k,b+rail/2,-1,0,r-l-2*k),
            ("right",r-rail/2,t-k,0,-1,t-b-2*k)):
            seed = round((length/2-first)/grid)
            require(seed>=0 and margin<=first+seed*grid<=length-margin,
                    f"No usable grid hole on {name}")
            for i in range(seed%stride,int(length/grid)+1,stride):
                s = first+i*grid
                if margin<=s<=length-margin:
                    yield name,s,x+u*s,y+v*s,dia

    cross = f.get("cross_pattern")
    width = f["cross_tube_width"]
    if cross and width:
        pitch,margin,offset = cross["pitch"],cross["end_clearance"],cross["offset"]
        length = r-l-2*rail
        require(pitch>0 and edge<=margin<=length/2 and abs(offset)+edge<=width/2,
                "Invalid cross tube hole settings")
        n = int((length/2-margin)/pitch)
        for i in range(-n,n+1):
            s = length/2+i*pitch
            yield "cross",s,l+rail+s,f.get("cross_tube_y",0)+offset,dia


def study(c):
    f = c["frame"]
    r,tool = c["radius"], c["cutter_diameter"]/2
    pitch,rib,gap,web = (c[k] for k in ("pitch","rib","clearance","min_web"))
    require(r>tool>0 and pitch>sqrt(2)*rib and rib>=web>0 and gap>=0
            and c["thickness"]>0 and c["hole_margin"]>=web and c["border"]>=web,
            "Invalid stock, spacing or cutter. Radius must exceed cutter radius.")
    w,h = f["width"]/2,f["length"]/2
    if f["custom_outline"]:
        raw = Polygon(f["custom_outline"])
    else:
        # Move notch legs inward so concave fillets clear the wheel reserve.
        k = f["corner_reserve"]
        if k:
            a = k+r*(1-1/sqrt(2))+.001
            require(0<a<min(w,h),"Corner reserve exceeds frame")
            raw = union_all([box(-w,-h+a,w,h-a),box(-w+a,-h,w-a,h)])
        else:
            raw = box(-w,-h,w,h)
    require(raw.is_valid,"Invalid frame outline")
    blank = Profile(raw,r,True)
    sheet = blank.shape
    left,bottom,right,top = sheet.bounds
    rail = f["rail_width"]
    usable = sheet.buffer(-rail)
    blocks = [Polygon(p) for p in c["robot_keepouts"]]
    if f["cross_tube_width"]:
        t = f["cross_tube_width"]/2
        cy = f.get("cross_tube_y",0)
        blocks.append(box(left,cy-t,right,cy+t))
    obstacles = union_all(blocks)
    pads, slots, drills = [], [], []
    def reserve(name,pad):
        require(usable.covers(pad),f"{name} outside usable frame")
        require(obstacles.is_empty or (pad.disjoint(obstacles) and pad.distance(obstacles)>=gap),
                f"{name} conflicts with a robot keepout")
        for other,q in pads:
            require(pad.disjoint(q) and pad.distance(q)>=gap,f"{name} conflicts with {other}")
        pads.append((name,pad))

    battery = c.get("battery")
    if battery:
        x,y = battery["center"]
        a,b = [z/2 for z in battery["seat"]]
        reserve("battery",box(x-a,y-b,x+a,y+b))
    for row in c["equipment"]:
        reserve(row[0], place(*row[:4])[0])

    # Only generate attachment features after the placement checks pass.
    drills.extend(row[2:] for row in tube_holes(c,sheet.bounds))
    drills.extend(f["additional_holes"])
    if battery:
        dx,dy = [z/2 for z in battery["post_spacing"]]
        sw,sh = [z/2 for z in battery["slot"]]
        sr = min(r,sh-.005)
        require(sr>tool and dx+battery["post_drill"]/2<a and dy+sh<b and sw<a,
                "Battery strap or post does not fit seat/tool")
        for yy in (y-dy,y+dy):
            slots.append(Profile(box(x-sw,yy-sh,x+sw,yy+sh),sr))
            drills.extend((xx,yy,battery["post_drill"]) for xx in (x-dx,x+dx))
    for row in c["equipment"]:
        drills.extend(place(*row)[1])
    features = [p.shape for p in slots]
    for x,y,d in drills:
        require(d>0,"Invalid drill")
        features.append(Point(x,y).buffer(d/2,quad_segs=48))
    for i,p in enumerate(features):
        require(sheet.contains(p) and sheet.boundary.distance(p)>=web,"Hole too near edge")
        require(all(p.distance(q)>=web for q in features[:i]),"Attachment spacing")
        require(all(p.disjoint(q) for q in blocks[:len(c["robot_keepouts"])]),"Blocked attachment")

    # Footprints constrain placement only. Reserve local material at each attachment.
    margin = c["hole_margin"]
    protected = [Polygon(p) for p in c["robot_keepouts"]+c["solid_zones"]]
    lands = [
                      box(a-margin,b-margin,d+margin,e+margin)
                        for a,b,d,e in (p.bounds for p in features)]
    keep = union_all(protected+lands)
    field = raw.buffer(-c["border"],join_style="mitre")-union_all(protected)
    cuts = []
    a = (pitch-sqrt(2)*rib)/2
    n = ceil(2*max(map(abs,sheet.bounds))/pitch)+1
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            if (i+j)%2:
                continue
            x,y = i*pitch/2,j*pitch/2
            cell = Polygon([(x-a,y),(x,y+a),(x+a,y),(x,y-a)])
            # Trim the cell along one side of each mounting land. A single
            # supporting line avoids a reentrant notch or a lost whole cell.
            for land in lands:
                if not cell.intersects(land):
                    continue
                x0,y0,x1,y1 = land.bounds
                extent = (n+2)*pitch
                sides = [box(-extent,-extent,x0,extent),box(x1,-extent,extent,extent),
                         box(-extent,-extent,extent,y0),box(-extent,y1,extent,extent)]
                cell = max((cell & side for side in sides),
                           key=lambda q:q.buffer(-r).area)
                if not cell.area:
                    break
            clipped = cell & field
            for p in getattr(clipped,"geoms",[clipped]):
                if not p.area or p.buffer(-r).area<=c["min_core_area"]:
                    continue
                # Omit tight or reentrant fragments instead of reducing radius.
                if p.convex_hull.area-p.area>1e-8:
                    continue
                try:
                    candidate = Profile(p,r)
                except ValueError:
                    continue
                q = candidate.shape
                if (sheet.contains(q) and sheet.boundary.distance(q)>=web
                    and q.intersection(keep).area<1e-8
                    and all(q.distance(z)>=margin-1e-7 for z in features)
                    and all(q.distance(z.shape)>=rib-1e-7 for z in cuts)):
                    cuts.append(candidate)
    pan = sheet-union_all(features+[p.shape for p in cuts])
    require(pan.is_valid and pan.geom_type=="Polygon" and
            len(pan.interiors)==len(features)+len(cuts),"Disconnected sheet or merged cuts")
    # Cutter reach from waste side, including concave exterior notches.
    outside = sheet.envelope.buffer(3*tool)-sheet
    for waste in [outside]+[p.shape for p in slots+cuts]:
        swept = waste.buffer(-tool,quad_segs=48).buffer(tool,quad_segs=48)
        target = waste.intersection(sheet.boundary.buffer(.002)) if waste is outside else waste
        require((target-swept.buffer(.0005)).area<1e-8,"Cutter cannot reach profile")
    return blank,slots,cuts,drills,pan,pads


def preview(path,pan,pads):
    l,b,r,t = pan.bounds
    paths = ["M"+" ".join(f"{x:.5f},{-y:.5f}" for x,y in ring.coords)+"Z"
             for ring in [pan.exterior,*pan.interiors]]
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{l-1} {-t-1} {r-l+2} {t-b+2}">',
           f'<path fill="#236078" fill-rule="evenodd" d="{" ".join(paths)}"/>']
    for label,p in pads:
        xy = " ".join(f"{x},{-y}" for x,y in p.exterior.coords)
        svg.append(f'<polygon points="{xy}" fill="none" stroke="#e9c787" stroke-width=".05"/>')
        svg.append(f'<text x="{p.centroid.x}" y="{-p.centroid.y}" font-family="sans-serif" font-size=".37" text-anchor="middle" fill="#123849" stroke="white" stroke-width=".055" paint-order="stroke">{label.upper()}</text>')
    path.write_text("".join(svg)+"</svg>",encoding="utf8")




