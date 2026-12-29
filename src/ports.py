from __main__ import *
from metal import *
from structure import A
def ports():
 m=Batch('星港   /   Exodus hubs',harbors);net=Batch('子午线   /   Heat exchange lattice',skel)
 rng=random.Random(12371);u=rng.uniform;rr=rng.random;pick=rng.choice
 # Radiator ribs carried by the old meridian towers
 for j,(l,st,en,r,thick) in enumerate([(-40,-79,88,45.12,1.04),(-63,-71,84,45.52,.42),(-17,-52,-19,45.02,.68),(-16,41,78,45.71,.72),(9,51,100,45.7,.43),(-103,-123,69,46.2,.56)]):
  n=int((en-st)/1.41)
  dt=rad(en-st)/n
  for k in range(n):
   t=rad(st)+dt*(k+.5)
   if k%52 in (42,43,44) or rr()<.021:continue
   x,y,z=tangent(A,rad(l),t);p=C+z*r;w=thick
   if k%4==0:
    net.slab(p-z*1.1,x,y,z,w*1.52,.66,2.69,0,.17)
    net.box(p,x,y,z,w*1.72,.35,1.19,3)
    if k%8==0:net.box(p+z*.68,x,y,z,w*1.128,.061,.084,pick([6,7,8,4]))
   net.box(p,x,y,z,w,dt*r*1.009,.31*w,0)
   net.box(p-z*.47,x,y,z,w*.89,dt*(r-.43)*1.009,.21*w,3)
   for s in (-1,1):
    b=p+x*(w*.508*s)
    net.box(b+z*.128,x,y,z,.135*w,dt*r*1.006,.238,6 if s==1 else 4)
    net.box(b-z*.45,x,y,z,.081,dt*r*1.003,.18,6)
    net.rod(b+y*dt*r*.5,b-y*dt*r*.5-z*.45,.078,4)
   end=p+z*.16
   net.box(end,x,y,z,w*.64,dt*r*.927,.091,1 if k%3 else 5)
   if k%24<16:net.box(p+z*.219,x,y,z,.041,dt*r*.99,.041,4 if j%2==0 or k%9 else 8)
 def turret(q,x,y,z,s):
  m.slab(q+z*1.52*s,x,y,z,.69*s,.78*s,3.35*s,0,.13*s)
  for side in (-1,1):
   a=q+x*side*.32*s
   m.box(a+z*1.71*s,x,y,z,.17*s,.56*s,s*3.56,3)
   m.rod(a+z*1.8*s,a+z*4.37*s,.045*s,6)
  for i in range(17):
   a=q+z*(1.02+.115*i)*s
   m.box(a,x,y,z,.956*s,.85*s,.062*s,6 if i%6!=0 else 4)
  m.cylinder(q+z*s*3.35,x,y,z,.245*s,1.29*s,1,16)
  m.cylinder(q+z*s*4.33,x,y,z,.072*s,2.42*s,6,10)
  for k in range(7):m.cylinder(q+z*s*(3.56+.112*k),x,y,z,.341*s,.046*s,4 if k!=1 else 8,18)
  m.box(q+z*5.56*s,x,y,z,.047*s,.064*s,.07*s,8)
 for lon,lat,scale in [(-40,24,1.0),(-40,-26,.71),(-40,61,.45),(-63,6,.57),(-17,-39,.52),(8,63,.74),(-102,25,.68)]:
  x,y,z=tangent(A,rad(lon),rad(lat));p=C+z*(R+.71)
  def drum(r,lo,hi,mat):
   m.cylinder(p+z*(lo+hi)*.5*scale,x,y,z,r*scale,(hi-lo)*scale,mat,80)
  def band(r0,r1,lo,hi,mat,segments=126,gap=.043,subs=1):
   for j in range(segments):
    if subs>1 and j%subs==0:continue
    a=(j+gap)*tau/segments;b=(j+1-gap)*tau/segments
    l=x*cos(a)+y*sin(a);r=x*cos(b)+y*sin(b)
    pt=[p+z*lo*scale+h*sz*scale for h,sz in [(l,r0),(l,r1),(r,r1),(r,r0)]]
    m.add(pt,[x+z*(hi-lo)*scale for x in pt],pick(mat) if type(mat)==list else mat)
  drum(3.39,-2,.52,0);drum(3.16,.48,.9,3);drum(2.77,.88,.97,5)
  band(2.65,3.25,.89,1.66,[1,1,2,3,4],40,.041,5)
  band(2.89,3.05,1.65,1.738,6,80,.018,10)
  band(2.44,2.56,.91,1.465,4,82,.018)
  band(2.29,2.37,.92,1.173,8,160,.135,5)
  band(1.54,2.13,.971,1.415,[0,1,6,7],92,.18)
  band(1.34,1.57,1,1.698,6,120,.007)
  band(.97,1.32,1,1.643,0,60,.041,6)
  drum(.76,.95,1.56,4);drum(.697,1.49,1.79,5)
  for j in range(8):
   t=tau*j/8;tx=x*cos(t)+y*sin(t);ty=z.cross(tx)
   q=p+tx*(3.76*scale)+z*.81*scale
   m.slab(q,tx,ty,z,2.26*scale,.98*scale,1.22*scale,0,.134*scale)
   for k in (-1,1):m.box(q+ty*k*.423*scale+z*.43*scale,tx,ty,z,2.04*scale,.18*scale,.63*scale,6)
   if j%2==0:turret(q,tx,ty,z,scale*u(.4,.91))
  turret(p+z*1.46*scale,x,y,z,scale*.9)
 # Dense strands of old antennae and super-long, articulated docking harbours
 for lon,lat,height,w in [(-84,21,12.21,1.64),(-98,45,6.95,1.09),(-68,-16,8.5,.87),(-53,-39,6.72,.76),(-26,11,5.02,.91),(-69,46,9.96,1.29),(-47,42,6.3,.65),(-12,-22,4.1,.64),(21,-48,8.23,1.11),(-133,7,8.21,.85)]:
  x,y,z=tangent(A,rad(lon),rad(lat));p=C+z*(R+.279)
  m.slab(p+z*.42,x,y,z,2.46*w,2.38*w,2.44,0,w*.41)
  m.box(p+z*height*.4,x,y,z,.74*w,.79*w,height*.92,1)
  for k in (-1,1):
   for j in (-1,1):
    q=p+(k*x+j*y)*.452*w
    m.rod(q,q+z*height,.125*w,6)
    m.rod(q+z*height*.65,q+z*height*u(1.1,1.46),.04*w,6)
    m.rod(p+(k*x+j*y)*.901*w,q+z*height*.58,.129*w,4)
  for i in range(15):
   h=(.2+.045*i)*height
   m.box(p+z*h,x,y,z,w*1.39,w*1.41,.11,3 if i%4 else 0)
   if i%3==2:m.box(p+z*(h+.081),x,y,z,w*1.21,w*1.221,.043,6 if i%2 else 8)
  for j in range(42):
   q=p+x*u(-2,2)*w+y*u(-1.54,1.54)*w
   v=u(1,height*.53)
   m.box(q+z*.5*v,x,y,z,u(.11,.36),u(.11,.33),v,pick([1,0,6,7,5]))
   if rr()<.43:m.rod(q+z*v,q+z*v*u(1.14,1.96),u(.014,.055),6)
  turret(p+z*height*.81,x,y,z,w*.661)
 m.flush();net.flush()
 log('transit ports')

