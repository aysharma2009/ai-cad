from pathlib import Path
import sys
from vtkmodules import vtkCommonDataModel
sys.modules["vtk"] = vtkCommonDataModel
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

for path in sorted(Path("cad/components/.cache").glob("*.step")):
    if "20dp" in path.name:
        continue
    wp = cq.importers.importStep(str(path))
    print(path.name, "\n", end="")
    for solid in wp.solids().vals():
        b = solid.BoundingBox()
        print("  bounds:", tuple(round(v, 4) for v in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)), "valid:", solid.isValid())
        cylinders = set()
        for face in cq.Workplane(obj=solid).faces("%CYLINDER").vals():
            cylinder = BRepAdaptor_Surface(face.wrapped).Cylinder()
            axis = cylinder.Axis()
            point, normal = axis.Location(), axis.Direction()
            pb = face.BoundingBox()
            cylinders.add(tuple(round(v, 4) for v in (cylinder.Radius(), point.X(),point.Y(),point.Z(),normal.X(),normal.Y(),normal.Z(),pb.xmin,pb.xmax,pb.ymin,pb.ymax,pb.zmin,pb.zmax)))
        print("  cylinders:", sorted(cylinders, reverse=True)[:15])
