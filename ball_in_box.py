import math
import netgen.occ as net
import ngsolve as ng

ball = net.Sphere(net.Pnt(0,0,0), r=0.02)
ball.mat("metal")
ball.maxh = 0.005
# default units are meters, so r=0.02 --> 2cm radius
# line below uses 0.2 m --> 0.2m*2=40cm side lenghts
box = net.Box(net.Pnt(-0.2,-0.2,-0.2), net.Pnt(0.2,0.2,0.2))
box.faces.name = "walls"

air = (box - ball).mat("air")
geo = net.OCCGeometry(net.Glue([air, ball]))
#makes the object into tetrahedra
mesh = ng.Mesh(geo.GenerateMesh(maxh=0.05))
#bends the straight edges of the tetrahedra
mesh.Curve(3)

print ("elements:", mesh.ne)
print ("vertices:", mesh.nv)
print ("materials:", mesh.GetMaterials())
print ("boundaries:", set(mesh.GetBoundaries()))

