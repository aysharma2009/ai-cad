from bellypan import settings, study, preview, HERE, require
from mounts import ROOT, PARTS, place
from hashlib import sha256
from OCP.gp import gp_Pnt,gp_Vec,gp_Ax2,gp_Dir,gp_Circ
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire)
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer, STEPControl_Reader, STEPControl_AsIs
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID


def point(x,y):
    return gp_Pnt(x*25.4,y*25.4,0)


from OCP.GC import GC_MakeArcOfCircle

from pathlib import Path
import sys


def wire(profile):
    builder = BRepBuilderAPI_MakeWire()
    def xyz(z):
        return point(z.real,z.imag)
    for i,(a,b,c) in enumerate(profile.arcs):
        previous = profile.arcs[i-1][2]
        builder.Add(BRepBuilderAPI_MakeEdge(xyz(previous),xyz(a)).Edge())
        arc = GC_MakeArcOfCircle(xyz(a),xyz(b),xyz(c)).Value()
        builder.Add(BRepBuilderAPI_MakeEdge(arc).Edge())
    return builder.Wire()


def export(config, stem):
    blank, slots, cuts, drills, drawing, pads = study(config)
    face = BRepBuilderAPI_MakeFace(wire(blank),True)
    for profile in slots+cuts:
        face.Add(wire(profile))
    for x,y,d in drills:
        circle = gp_Circ(gp_Ax2(point(x,y),gp_Dir(0,0,-1)),d*12.7)
        face.Add(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle).Edge()).Wire())
    pan = BRepPrimAPI_MakePrism(face.Face(),gp_Vec(0,0,-25.4*config["thickness"])).Shape()
    assert BRepCheck_Analyzer(pan).IsValid()
    path = str(stem.with_suffix(".step"))
    writer = STEPControl_Writer()
    writer.Transfer(pan,STEPControl_AsIs)
    writer.Write(path)
    reader = STEPControl_Reader()
    reader.ReadFile(path)
    reader.TransferRoots()
    result = reader.OneShape()
    solids = TopExp_Explorer(result,TopAbs_SOLID)
    assert solids.More() and BRepCheck_Analyzer(result).IsValid()
    solids.Next()
    assert not solids.More()
    import csv
    from bellypan import tube_holes
    with stem.with_name(stem.name+"-tubes.csv").open("w",newline="") as stream:
        rows = csv.writer(stream)
        rows.writerow(["tube","from_start_in","pan_x_in","pan_y_in","diameter_in"])
        rows.writerows(tube_holes(config,blank.shape.bounds))
    preview(stem.with_suffix(".svg"),drawing,pads)
    print(path,len(cuts),"pockets",len(drills),"holes",len(slots),"slots passed")


if __name__ == "__main__":
    for key, part in PARTS.items():
        assert sha256((ROOT/part["file"]).read_bytes()).hexdigest() == part["sha256"].lower()
        for angle in (0,90,180,270):
            pad, holes = place(key,1,2,angle,3 if part["centers"] else None)
            from shapely import Point
            assert all(pad.contains(Point(x,y)) for x,y,d in holes)
    if len(sys.argv)>1:
        src = Path(sys.argv[1])
        export(settings(src),src.with_suffix(""))
    else:
        for size in (26,28):
            c = settings()
            c["frame"].update(width=size,length=size)
            export(c,HERE/f"bellypan-{size}")


