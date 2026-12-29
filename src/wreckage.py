from __main__ import *
from metal import *
def debris():
 T=Batch('浮岛   /   fractured rafts',ruins);D=Batch('星屑   /   orbital bolts',ruins)
 # Fragments of a split graphite composite, loose conductor strips, angular shards.
 def shatter(p,size,seed,big=False):
  r=random.Random(seed);rr=r.random;u=r.uniform;pick=r.choice
  x,y,z=tangent(axis(u(-180,180),u(-38,41)),u(-1.24,1.24))
  w=size;d=u(.29,.74)*size;h=size*u(.024,.164)
  tone=pick([0,1,1,2,3,5,6,7,5,5])
  if size<.28:
   if rr()<.42:
    D.box(p,x,y,z,size,size*u(.069,.54),size*u(.06,.29),tone)
   else:
    t=[p+x*(w*u)+y*(d*v) for u,v in ((-.55,.1),(.17,-.64),(.5,.46))]
    D.add(t,[pt+z*h for pt in t],tone)
   return
  # A polygon with a torn long edge
  poly=[(-.52,-.32),(-.41,-.491),(.19,-.493),(.47,-.34),(.51,.01),(.31,.078),(.32,.31),(.182,.22),(.06,.44),(-.11,.22),(-.23,.5),(-.36,.21),(-.51,.16)]
  pts=[p+x*(a*w)+y*(b*d*u(.61,1.17)) for a,b in poly]
  T.add(pts,[pt+z*h for pt in pts],tone)
  k=rr()
  if size<.87 and k<.82:return
  for j in range(2 if not big else 6):
   off=p+x*w*u(-.32,.32)-y*d*.12+z*h
   T.box(off,x,y,z,w*u(.024,.17),d*u(.33,1.22),h*u(.28,1.43),pick([1,3,4,5,6]))
  for t in (-1,1):
   T.box(p+z*h*.5+x*t*w*.312,x,y,z,.029*w,d*1.3,h*1.62,pick([0,4,6]))
  if big:
   T.slab(p-y*.06*d-z*h*.164,x,y,z,w*.72,d*.63,.41*h,0,h*.25)
   for t in range(19):
    q=p+x*u(-.39,.39)*w+y*u(-.18,.21)*d+z*h*.71
    T.rod(q,q+z*h*u(.15,1.6)+y*u(.08,.48)*d,w*u(.002,.022),pick([1,3,4,5,6]))
   for side in (-1,1):
    for j in range(10):
     q=p+y*d*side*.24-z*h*.2+x*w*(j/13-.37)
     T.rod(q,q+x*w/13+z*h*.93,w*.006,6)
 def center(x,z,y):
  return V((x*(180+y)/180,y,z*(180+y)/180))
 r=random.Random(950);rr=r.random;u=r.uniform;gn=r.gauss;pick=r.choice
 # The rupture widens into the upper right quadrant. Falling fragments follow the old orbit.
 clusters=[(-22,18,-45,7,4,230,.94),(-29,3,-47,2.8,9,240,1.04),(-17,-15,-46,7,3,230,.93),
 (3,-10,-43,10,4,495,1.32),(21,-4,-30,9,5.3,570,1.3),(29,-13,-5,6,6,201,1.0),(12,21,-22,7,4,352,.9),
 (27,23,-12,9,7,480,1.2),(39,27,13,13,5,490,1.23),(53,8,-24,7,5,330,1.14),
 (34,9,-28,8,8,220,.98),(6,39,-17,6,5,310,.78),(-5,-37,-23,10,6,331,1.05),
 (-58,27,-23,6,5,290,.69),(-55,-21,-7,10,5,242,.69),(-66,-25,-26,8,4,220,.91),(-60,2,18,7,16,463,.84),
 (-74,-39,-67,9,4,275,1.16),(-37,-37,34,9,6,221,.8),(68,20,-14,9,4,196,.74)]
 for h,(x0,z0,y0,sx,sz,count,scale) in enumerate(clusters):
  for k in range(count):
   spread=.22+rr()*1.4
   v1=gn(0,spread);v2=gn(0,spread)
   x=x0+v1*sx;z=z0+v2*sz+.217*v1*sx
   depth=max(-99,min(68,y0+gn(0,10)))
   radius=math.hypot(x+14,z-4)
   if radius<22 and rr()<.63:continue
   if math.hypot(x-58,z+22)<11:continue
   size=(.024+rr()**4*.182+rr()**35*1.29)*scale
   if radius<22:size*=.72
   p=center(x,z,depth)
   shatter(p,size*(180+depth)/180,h*7120+k+48)
 # Masses with recognizable ribs. Trailing fields of shrapnel.
 for k,(x,z,depth,size) in enumerate([(35,23,-3,5.02),(42,23,9,2.4),(36,28,9,1.8),(18.9,10.8,-39,1.34),(6,-4,-35,1.7),(20,-6,-27,4.12),(30,-9,-20,3.56),(-15.6,20,-50,1.47),(-23,12,-49,1.58),(-66,20,-41,2.76),(-75,-33,-76,4.6),(-68,-38,-77,2.4),(47,8,-26,2.62),(46,38,18,3.14),(-3,-37,8,3.25),(-54,32,-38,1.27),(8,36,-32,3.13)]):
  shatter(center(x,z,depth),size*(180+depth)/180,k+71381,True)
  for i in range(56):
   shatter(center(x+gn(0,size*.48),z+gn(0,size*.34),depth+u(-3,3)),size*u(.008,.076),8000+k*77+i)
 # Bladed crescent of dim thermal fragments. Kept away from the visitor.
 for j in range(3900 if a.detail else 1500):
  phi=u(-pi,pi);axes=axis(19,10.3)
  x,y,z=tangent(axes,phi)
  p=C+z*(gn(78,5))+y*gn(0,2.1)
  sz=u(.024,.066)+rr()**9*.22
  if rr()<.26:
   D.box(p,x,y,z,sz,sz*.54,sz*.52,pick([8,8,4,7,6,10,7]))
  else:shatter(p,sz,800072+j)
 # Tiny heat-catching splinters concentrate at the leading edges of the fracture.
 for i in range(8600):
  q=pick([(-39,31,12,6),(-56,-18,10,6),(-33,-34,15,4),(29,26,14,6),(35,20,9,7),(35,-4,10,7),(18,-17,9,9),(16,-29,11,9),(-12,37,22,7),(21,1,6,5)])
  x0=gn(q[0],q[2]);z0=gn(q[1],q[3])+.231*(x0-q[0])
  if math.hypot(x0-58,z0+22)<14 or math.hypot(x0+14,z0-4)<26:continue
  p=center(x0,z0,u(-65,21))
  x,y,z=tangent(axis(u(-59,59),u(-17,19)),u(-2,2))
  sz=.018+.074*rr()**3
  D.box(p,x,y,z,sz*u(.8,1.56),sz*.57,sz*.5,pick([4,7,6,6,8,8,8,10,10,1,7,4,6]))
 D.flush();T.flush()
 log('shards')
