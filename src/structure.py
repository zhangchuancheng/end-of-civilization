from __main__ import *
from metal import *
import micros
A=axis(19,14)
def fracture(p):
 u,v=project(p);x=(u+14)/44.1;z=(v-4)/44.1
 if p.y<10:
  edge=-.409+.143*cos(9*z+.38)+.084*cos(z*23+1.6)+.92*z**2
  edge+=.42*exp(-((z+.69)/.13)**2)+.10*exp(-((z-.77)/.093)**2)
  score=edge-x
  if -.76<z<-.5 and .42<x<.79:score+=.13
  if x<-.73 and -.28<z<.33:score-=.055
 else:
  edge=-.689+.055*cos(z*15-.1)+1.33*z**2+.142*sin(z*6+.2)
  score=edge-x
 # Detached islands
 score=max(score,.151-math.hypot((x-.684)*.75,(z-.571)*1.39),.093-math.hypot((x-.783)*.83,(z+.44)*1.5))
 return score
def shell():
 skin=Batch('外层 / Carbon shields',cage);base=Batch('内层 / Laminate',cage);T=Batch('龙骨 / Keel',skel)
 G=Batch('器件 / Sinks',skel);B=Batch('休眠城市 / Arcology',harbors);L=Batch('余烬 / Pilot lights',harbors)
 r=random.Random(1466);rr=r.random;u=r.uniform;pick=r.choice
 def district(p,x,y,z,w,d,scale,seed):
  r=random.Random(seed);rr=r.random;u=r.uniform;pick=r.choice
  nc=int(w*d*1.1)+4
  B.slab(p+z*.08,x,y,z,w*.86,d*.52,.21,0,.36)
  for j in range(nc):
   off=p+x*u(-.407,.407)*w+y*u(-.22,.22)*d
   height=(.22+rr()**4*scale)*min(w,d)*.74
   ax=min(.39,u(.12,.38)+.025*height);ay=ax*u(.72,1.44)
   tone=pick((0,1,1,5,5,6,2,3,7))
   B.box(off+z*(height*.48),x,y,z,ax,ay,height,tone)
   if height>1.23:
    B.box(off+z*height,x,y,z,ax*.65,ay*.68,height*.2,pick([5,6,1]))
    B.box(off+z*(height*.66),x,y,z,ax*1.22,ay*1.23,.08,6)
    h=height*u(.16,.82)
    B.rod(off+z*height,off+z*(height+h),u(.016,.054),6)
    if rr()<.18:L.box(off+z*(height+h),x,y,z,.04,.04,.039,8)
   if rr()<.24:
    L.box(off+z*height*.62-y*ay*.5,x,y,z,ax*.61,.019,.021,8)
 def guts(p,x,y,z,w,d,seed,broken):
  r=random.Random(seed);u=r.uniform;rr=r.random;pick=r.choice
  for k in range(r.randint(7,22)):
   s=u(.11,.84);v=u(.09,.51);h=u(.22,1.54)
   m=p+x*u(-w*.46,w*.46)+y*u(-d*.4,d*.4)
   if broken:
    s*=u(.36,1.14);h*=1.33
   G.box(m+z*(h*.5-.45),x,y,z,s,v,h,pick([0,1,5,3,6,7,5,5]))
   if rr()<.26:G.box(m+z*(h-.426),x,y,z,s*.69,v*.58,.061,6)
  for k in (-1,1):
   c=p+y*(k*(d*.5-.21))
   for i in range(7):
    p1=c+x*((i/7-.5)*w)+z*(-.73 if i%2 else .58)
    p2=c+x*(((i+1)/7-.5)*w)+z*(.58 if i%2 else -.73)
    if not broken or rr()<.72:G.rod(p1,p2,u(.055,.112),pick([1,6,7]))
  if broken:
   for k in range(r.randint(1,5)):
    c=p+x*u(-.4,.4)*w+y*u(-.4,.4)*d
    G.rod(c,c+x*u(-1.7,2.8)+y*u(-2.6,1.64)+z*u(.4,2),u(.027,.085),pick([5,6,7]))
 def rends(p,x,y,z,w,d,seed):
  r=random.Random(seed*18);rr=r.random;u=r.uniform;pick=r.choice
  for k in range(r.randint(11,27)):
   ox=u(-.5,.5);oy=u(-.5,.5)
   point=p+x*w*ox+y*d*oy+z*u(-.86,.43)
   turn=Matrix.Rotation(u(-.3,.3),3,y)@Matrix.Rotation(u(-.38,.38),3,z)
   xb,yb,zb=turn@x,turn@y,turn@z
   length=u(.26,1.28)
   height=u(.033,.159)
   if k%3:
    G.box(point+xb*w*.11,xb,yb,zb,w*length*.53,d*u(.011,.091),height,pick([0,1,4,5,6,7]))
   else:
    G.box(point,yb,-xb,zb,d*length*.63,w*u(.007,.052),height,pick([1,5,6,7]))
  if rr()<.72:
   o=p+x*w*.37-z*.52
   n=r.randint(4,9)
   for k in range(n):
    h=u(1,3.21);q=o+y*d*(k/n-.5)
    t=q+x*h+z*u(-.5,.5);a=q+(t-q)*u(.32,.84)+y*u(-.31,.31)
    G.rod(q,a,.053,6);G.rod(a,t,.032,4 if k%3==1 else 1)
 def plate(p,x,y,z,w,d,h,shade,seed):
  r=random.Random(seed);u=r.uniform;rr=r.random;pick=r.choice
  cut=u(.08,.48)
  skin.slab(p+z*h*.5,x,y,z,w,d,h,shade,cut)
  s=p+z*h
  if a.detail and p.y<10:micros.nacelles(s,x,y,z,w,d,seed)
  if rr()<.52:
   k=pick([-1,1]);c=s-y*(k*d*.34)
   skin.box(c+z*.027,x,y,z,w*.88,.081,.062,5)
   if rr()<.69:skin.box(c+z*.061,x,y,z,w*.76,.024,.019,pick([4,6,7,8,6,6]))
  if rr()<.22:
   n=r.randint(4,12);off=s+x*u(-.29,.16)*w+y*u(-.22,.22)*d
   for j in range(n):skin.box(off+x*(j*.081)+z*.071,x,y,z,.052,d*.29,.13,5 if j%2==0 else 6)
  if rr()<.2:
   c=s+x*u(-.19,.19)*w+y*u(-.21,.21)*d;ra=.135*min(w,d)
   skin.cylinder(c+z*.081,x,y,z,ra,.17,5,24)
   skin.cylinder(c+z*.182,x,y,z,ra*.81,.052,pick([6,4,1]),24)
   skin.cylinder(c+z*.21,x,y,z,ra*.63,.044,0,24)
  if rr()<.17 and w>3:
   v=s-x*w*.28
   for j in range(r.randint(3,9)):
    skin.box(v+x*(j*.183)+z*.067,x,y,z,.135,d*.32,.139,pick([5,5,6,7]))
 angles=[-90,-84,-77,-70,-62,-58,-51,-45,-36,-30,-26,-18,-11,-5,-2,5,11,19,25,29,38,46,53,61,65,73,79,86,90]
 angles=sorted(angles+[(u0+v0)*.5 for u0,v0 in zip(angles,angles[1:]) if (v0-u0)>5 and v0 not in (-30,11,38,61)])
 for j in range(len(angles)-1):
  b0,b1=map(rad,angles[j:j+2]);lat=(b0+b1)/2
  count=max(6,round(tau*R*cos(lat)/4.11))
  if 13<=j<=27:count=64
  dw=tau/count;w=2*R*cos(lat)*sin(dw*.5);d=(b1-b0)*R
  offset=0 if 13<=j<=27 else u(-.4,.4)
  for i in range(count):
   ang=(i+offset)*dw
   x,y,z=tangent(A,ang,lat);p=C+z*R
   score=fracture(p)+u(-.136,.136)
   if score<-.164:continue
   precarious=score<.069
   if score<-.067 and rr()<.58:continue
   naked=rr()<( .104 if score>.15 else .42) or score<0
   if precarious:
    turn=Matrix.Rotation(u(-.286,.281),3,x)@Matrix.Rotation(u(-.223,.22),3,y)
    x,y,z=turn@x,turn@y,turn@z;p=p+z*u(-1.58,2.7)
   seed=6354*j+i+10
   if score<.14:
    rends(p,x,y,z,w,d,seed)
    if a.detail:micros.split_edges(p,x,y,z,w,d,seed)
   if score>.035 and rr()>.076:
    base.slab(p-z*1.27,x,y,z,w*.955,d*.934,.496,0,.33)
    base.slab(p-z*1.576,x,y,z,w*.89,d*.77,.16,pick([5,3,4,0,1]),.32)
   for side in (-1,1):
    if naked and rr()<.27:continue
    te=p+x*(w*.472*side)
    T.box(te-z*.39,x,y,z,.133,d*.99,1.12,0)
    T.box(te+z*.395,x,y,z,.249,d*1.026,.17,1 if j%3 else 4)
    if side==-1:
     for k in range(4):T.box(te+y*(k*.25-.381)*d,x,y,z,.44,.153,1.14,6)
   for side in (-1,1):
    ts=p+y*(d*.458*side)
    if naked and rr()<.31:continue
    for hz in (-.79,.23):
     T.box(ts+z*hz,x,y,z,w*1.035,.195,.204,1 if hz>0 else 0)
     T.box(ts+z*(hz+.115),x,y,z,w*1.016,.081,.074,pick([4,6,7]))
   if naked or precarious or rr()<.38:guts(p-z*.23,x,y,z,w,d,seed,naked)
   if naked or score<.048:continue
   h=u(.21,.75)
   core=p+z*.37
   base.slab(core-z*.198,x,y,z,w*.936,d*.912,.49,5,.23)
   shade=pick([0,0,1,1,1,2,3,3,3,3,4] if j not in (4,9,13,18,22) else [0,0,1,4])
   split=rr()
   if split<.26:
    for k in (-1,1):
     plate(core+x*(w*.228*k),x,y,z,w*.435,d*.88,h*u(.63,1.23),shade if k<0 else pick([shade,1,3]),seed+k*94)
   elif split<.43:
    for k in (-1,1):
     plate(core+y*(d*.217*k),x,y,z,w*.9,d*.413,h*u(.76,1.32),shade,seed+k*112)
   else:plate(core,x,y,z,w*.90,d*.863,h,shade,seed*2)
   if rr()<.15 or (precarious and rr()<.26):
    district(core+z*h,x,y,z,w,d,u(.44,1.56),seed)
 for k in (skin,base,T,G,B,L):k.flush()
 micros.end()
 log('continents')
