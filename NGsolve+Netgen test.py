from netgen.occ import *
from ngsolve import Mesh

box = Box(Pnt(0,0,0), Pnt(1,1,1))
cyl = Cylinder(Pnt(1,0.5,0.5), X, r=0.3, h=0.5)

fused = box+cyl

print ("object type is:", type(box))
print ("type query tells:", box.type)

geo = OCCGeometry(fused)
mesh = Mesh(geo.GenerateMesh(maxh=0.2))
mesh.Curve(3)

#added these two lines, they print the number of elements and number of verticies
print (mesh.ne)
print (mesh.nv)


