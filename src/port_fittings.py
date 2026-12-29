"""Details for close inspection of the launch ports."""
from __main__ import *
from metal import *
from structure import A
def fittings():
 m=Batch('登港廊   /   boarding concourses',harbors)
 n=Batch('冷却管   /   coolant rings',harbors)
 h=Batch('栖居区   /   night terraces',harbors)
 g=random.Random(8837);pick=g.choice;u=g.uniform;rr=g.random
 for lon,lat,K in [(-40,24,1.0),(-40,-26,.71),(-40,61,.45),(-63,6,.57),(-17,-39,.52),(8,63,.74),(-102,25,.68)]:
  x,y,z=tangent(A,rad(lon),rad(lat));p=C+z*(R+.71)
  for j in range(40):
   t=tau*(j+.5)/40;vx=x*cos(t)+y*sin(t);vy=z.cross(vx)
   if j%5==0 or j%5==4:continue
   center=p+vx*2.916*K+z*1.666*K
   for side in (-1,1):
    q=center+vx*(.213*K*side)
    m.box(q,vx,vy,z,.102*K,.34*K,.055*K,5)
    for p1 in range(-3,4):
     m.box(q+vy*p1*.047*K+z*.03*K,vx,vy,z,.095*K,.026*K,.016*K,pick([6,7,1,4,3]))
   if j%3==2:
    m.slab(center+z*.106*K,vx,vy,z,K*.347,K*.32,K*.203,1,K*.053)
    m.cylinder(center+z*.22*K,vx,vy,z,.126*K,K*.054,6,16)
    m.cylinder(center+z*.255*K,vx,vy,z,.098*K,K*.026,5,16)
    m.cylinder(center+z*.275*K,vx,vy,z,.086*K,K*.018,7,16)
   for k in range(5):
    q=center+vx*.364*K+vy*(k-2)*.057*K-z*K*.46
    m.box(q,vx,vy,z,.22*K,.041*K,.459*K,0 if k%2 else 3)
    m.box(q+vx*.114*K,vx,vy,z,.022*K,.026*K,.387*K,pick([6,7,4]))
  for r0,z0 in [(1.16,1.68),(2.2,1.27),(3.52,.49),(3.62,.46)]:
   for j in range(105):
    t=tau*j/105;t2=tau*(j+1)/105
    d=x*cos(t)+y*sin(t);e=x*cos(t2)+y*sin(t2)
    q=p+z*z0*K+d*r0*K
    if rr()<.96:n.rod(q,p+z*z0*K+e*r0*K,K*.032,6 if j%13 else 7)
    if j%4==0:
     n.box(q,d,z.cross(d),z,.058*K,.057*K,.094*K,4)
  for i in range(8):
   t=tau*i/8;vx=x*cos(t)+y*sin(t);vy=z.cross(vx)
   center=p+vx*(3.76*K)+z*1.421*K
   for s in (-1,1):
    q=center+vy*s*.359*K
    m.box(q+z*.154*K,vx,vy,z,1.851*K,.052*K,.039*K,6)
    for k in range(17):
     m.box(q+vx*.109*(k-8)*K+z*.075*K,vx,vy,z,.014*K,.046*K,.209*K,4 if k%3 else 6)
   for k in range(8):
    q=center+vx*u(.58,1.06)*K+vy*u(-.28,.28)*K
    m.box(q,vx,vy,z,u(.087,.226)*K,u(.08,.133)*K,u(.16,.33)*K,pick([0,1,6,7]))
  # Habitation towers and glazed galleries hug the lower tier of each station.
  for t0 in (1.12,2.74,4.39,5.97):
   for j in range(23):
    t=t0+u(-.159,.159);vx=x*cos(t)+y*sin(t);vy=z.cross(vx)
    q=p+vx*u(3.4,4.47)*K-z*.27
    floors=g.randint(5,29)
    a1=u(.096,.273)*K;a2=u(.074,.174)*K;height=(.12+.042*floors)*K
    h.box(q+z*.5*height,vx,vy,z,a1,a2,height,pick([5,1,0,1,3]))
    h.box(q+z*height,vx,vy,z,a1*.73,a2*.74,.112*K,6)
    if rr()<.43:h.rod(q+z*height,q+z*(height+K*u(.099,.46)),.009*K,6)
    for k in range(3,floors,2):
     pt=q+z*((.042*k+.103)*K)
     h.box(pt,vx,vy,z,a1*1.124,a2*1.24,.013*K,6)
     if rr()<.25:h.box(pt+vx*a1*.52+z*.014*K,vx,vy,z,.012*K,a2*.84,.009*K,pick([4,7,8,9]))
 m.flush();n.flush();h.flush()
