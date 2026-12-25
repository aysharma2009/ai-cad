from OCP.STEPControl import STEPControl_Reader
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.GeomAbs import GeomAbs_Cylinder
import sys
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b);return [round(x,3) for x in b.CornerMin().Coord()+b.CornerMax().Coord()]
for path in sys.argv[1:]:
 r=STEPControl_Reader();r.ReadFile(path);r.TransferRoots();s=r.OneShape()
 print(path,bounds(s))
 it=TopExp_Explorer(s,TopAbs_FACE); found=set()
 while it.More():
  f=TopoDS.Face(it.Current());it.Next();a=BRepAdaptor_Surface(f)
  if a.GetType()!=GeomAbs_Cylinder or f.Orientation()!=TopAbs_REVERSED:continue
  cy=a.Cylinder();d=round(2*cy.Radius(),3)
  if not 1<=d<=14 or a.LastUParameter()-a.FirstUParameter()<1.5:continue
  k=max(range(3),key=lambda i:abs(cy.Axis().Direction().Coord(i+1)))
  p=[round(x,3) for x in cy.Location().Coord()];p.pop(k);b=bounds(f)
  found.add(('xyz'[k],d,*p,b[k],b[k+3]))
 for x in sorted(found): print(*x)
