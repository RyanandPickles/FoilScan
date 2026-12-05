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

muEmpty= 4 *math.pi*1e-7
mur=mesh.MaterialCF({"metal":1000}, default = 1)
# finite element space , hcurl is the unknowns, order =2 
# --> res, dirichlet --> set to value on walls
fes = ng.HCurl(mesh, order =2, dirichlet= "walls", nograds=True)
u, v = fes.TnT()
# u --> unknown, v --> test func
a = ng.BilinearForm(fes)
#converts so solver can read it
a += 1/(muEmpty*mur)*ng.curl(u)*ng.curl(v)*ng.dx + 1e-8/(muEmpty*mur)*u*v*ng.dx
# curl (1/mu) * curl(A)= 0, and curl(A) is the magnetic field.
a.Assemble()
# assembles it into one big matrix with small parts of the mesh coming together
gfu = ng.GridFunction(fes)
#gfu stores the answer value
gfu.Set(ng.CF((-0.5*ng.y, 0.5*ng.x, 0)), definedon=mesh.Boundaries("walls"))
#it puts the field of 1 on the walls, and it takes the curl (a measure of how much the field  rotates at one spot)
r = -a.mat * gfu.vec
#how far off it is
gfu.vec.data += a.mat.Inverse(fes.FreeDofs(), inverse="sparsecholesky") * r
# solves for magnetic field inside the box, freedofs mean that the wall value does not change
B = ng.curl(gfu)
#gfu is the vector, and curling it gives the magnetic field value
print ("field val @ center of ball:", B(mesh(0,0,0)))
# prints the value at the center
print ("field magnetic val near wall:", B(mesh(0.15,0,0)))
# shuold be about 1
print ("exact center", 3*1000/(1000+2))
#prints 2.994

