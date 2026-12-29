from __main__ import *
from metal import *
from mathutils import geometry
fine=Batch('分区阵列  /  valve groups',harbors)
pipes=Batch('毛细管网  /  distribution lines',skel)
shreds=Batch('散热鳞片  /  refractory tiles',skel)
wires=Batch('断缆  /  fibre bundles',skel)
def bezier(dataset,p1,p2,p3,p4,scale,mat,k):
 pts=geometry.interpolate_bezier(p1,p2,p3,p4,k)
 for h,i in zip(pts,pts[1:]):dataset.rod(h,i,scale,mat)
def nacelles(p,x,y,z,w,d,seed):
 r=random.Random(seed*137);rr=r.random;u=r.uniform;pick=r.choice
 # Pumps, articulated relay arrays and branching railings run along a single edge.
 if rr()<.28:return
 k=pick([-1,1])
 for l in range(r.randint(1,3)):
  q=p+y*d*k*u(.31,.49)+x*w*u(-.32,.25)
  n=r.randint(3,12)
  if rr()<.73:
   fine.box(q+z*.021,x,y,z,n*.088,.24,.046,5)
   for i in range(n):
    a=q+x*(i-n*.5+.5)*.087
    ht=.033+rr()**2*.177
    fine.box(a+z*(.029+ht*.5),x,y,z,.073,u(.084,.281),ht,pick([1,2,3,4,5,6,7]))
  else:
   fine.box(q+z*.048,x,y,z,.69,.53,.16,0)
   for i in range(5):
    for j in range(4):
     c=q+x*(i-2)*.124+y*(j-1.5)*.116
     fine.cylinder(c+z*.144,x,y,z,.043,.039,pick([1,7,5,6]),7)
 if rr()<.49:
  a=p+x*w*u(-.35,.07)+y*d*u(-.11,.14)+z*.027
  g=u(.039,.073);v=u(.14,.54)
  for i in range(r.randint(2,6)):
   b=a-y*(g*i);c=b+x*(w*v)
   pipes.rod(b,c,.022,6)
   pipes.rod(c,c+(x-y*k)*.149,.022,6)
   if i==1:pipes.rod(b,c,.033,7)
  for i in range(3):pipes.box(a+x*(v*w*i/2)-y*.091,x,y,z,.051,.32,.085,0)
 if rr()<.43:
  a=p-x*w*.391-y*d*u(-.26,.26)+z*.012
  n=pick([3,5,7,12]);f=pick([6,4,7,5,8,6])
  for j in range(n):
   b=a+y*(j-n/2)*.065
   if rr()<.83:fine.box(b,x,y,z,.096,.021,.026,f if j%5 else 6)
def split_edges(p,x,y,z,w,d,seed):
 r=random.Random(seed+41298);rr=r.random;u=r.uniform;pick=r.choice
 if p.y>12:return
 for j in range(r.randint(3,10)):
  origin=p+x*w*u(-.36,.48)+y*d*u(-.45,.45)+z*u(-.91,.12)
  wx=x*u(.4,1)+y*u(-.61,.61)+z*u(-.61,.61);wx.normalize()
  wy=wx.cross(z).normalized();wz=wx.cross(wy).normalized()
  h=u(.22,2.16);l=u(.094,.44)
  for k in range(r.randint(2,5)):
   q=origin+wy*k*.053;h*=u(.69,1.26)
   shreds.box(q+wx*h*.41,wx,wy,wz,h,.021,l,pick([0,1,2,4,5,6]))
  shreds.box(origin+wx*h*.22,wx,wy,wz,h*1.21,.076,.104,1)
  for k in range(r.randint(1,4)):
   b=origin+wx*u(.1,.44)*h+wz*.175
   shreds.box(b,wx,wy,wz,u(.12,.32),u(.12,.19),u(.096,.28),pick([5,6,7]))
 if rr()<.69:
  origin=p+x*.36*w+y*u(-.32,.32)*d-z*.16
  v=origin+x*u(.91,3.14)+z*u(-1.94,1.96)+y*u(-2.13,1.61)
  a=origin+x*u(1,3.43)+z*u(-1.31,1.38)
  b=v+x*u(-1.19,1.75)-y*u(-1.41,1.13)
  for j in range(r.randint(2,6)):
   bezier(wires,origin+y*.051*j,a+y*.064*j,b+y*u(-.54,.55),v+y*(j*.105)+z*u(-.41,.42),u(.009,.023),pick([1,4,5,6]),12)
 if rr()<.25:
  for s in (-1,1):
   origin=p-x*w*.311+y*s*d*.316
   bezier(wires,origin,origin-z*u(2,3),origin+x*w+z*u(-3,-1),origin+x*w*.79,.028,4,15)
def end():
 for batch in (fine,pipes,shreds,wires):batch.flush()

