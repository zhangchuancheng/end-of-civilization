from __main__ import *
from metal import *
def wheel(col,name,axes,radius,height,width,intervals,seed,kind):
 rail=Batch(name,col)
 rtc=random.Random(seed);u=rtc.uniform;rr=rtc.random;pick=rtc.choice
 def span(a1,a2,off,dy,w,d,i):
  k=radius+off
  def P(ang):
   x,y,z=tangent(axes,ang)
   return C+(height+dy)*y+k*z,z,y
  p,z,y=P(a1);q,Z,Y=P(a2)
  # The hoop section is constant, including at each joint.
  rail.add([p+z*(w*a)+y*(d*b) for a,b in [(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]],
           [q+Z*(w*a)+Y*(d*b) for a,b in [(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]],i)
 for j,(lo,hi) in enumerate(intervals):
  n=round(rad(hi-lo)*radius/(2.3 if kind=='artery' else 1.67))
  dw=rad(hi-lo)/n
  for i in range(n):
   t=rad(lo)+(i+.5)*dw;s=t-dw*.5;e=t+dw*.5
   x,y,z=tangent(axes,t);p=C+height*y+z*radius;l=dw*radius
   broken=i in (0,1,n-1,n-2)
   w=width
   if kind=='artery':
    for k in (-1,1):
     span(s,e,k*w*.5,.0,.187*w,.59*w,1 if k==1 else 4)
     span(s,e,k*w*.48,-.36*w,.23*w,.14*w,6)
     if rr()<.96:span(s,e,k*w*.415,.35*w,.16*w,.13*w,5 if k<0 else 6)
    if not broken and rr()>.13:
     span(s+.0003,e-.0003,0,0,.862*w,.38*w,pick([3,1,1,6,0,4]))
     if rr()<.69:span(s+.0004,e-.0004,0,-.26*w,.56*w,.18*w,pick([2,5,1,6]))
    if rr()<.82:
     rail.box(p,x,y,z,.18*w,1.04*w,1.42*w,1)
     rail.box(p-z*w*.68,x,y,z,w*.38,w*.74,w*.13,6)
     if i%4==0:rail.box(p+z*w*.736,x,y,z,.065*w,.086*w,.049*w,8)
    if i%9==3 and not broken:
     rail.slab(p,x,y,z,w*1.55,w*1.26,w*1.81,0,.29*w)
     for k in (-1,1):
      rail.box(p+x*k*w*.43,x,y,z,.152*w,w*1.43,w*2,6)
      rail.box(p+z*k*w*1.067,x,y,z,.61*w,w*.77,w*.39,4)
    for k in range(3):
     b=p+x*(-.5+k/3)*l;d=b+x*l/3
     rail.rod(b+z*w*.632+y*(w*.27*(-1)**k),d+z*w*.632-y*(w*.27*(-1)**k),w*.07,6)
    if i%2==0:rail.box(p,x,y,z,.091*w,.1*w,2.48*w,6)
    for k in (-1,1):
     if not broken or rr()<.53:span(s,e,k*1.24*w,.01*w,.063*w,.114*w,4 if k>0 else 6)
     if not broken and (j+i)%5!=1:span(s,e,k*1.03*w,.01*w,.034*w,.04*w,7)
    if not broken and rr()<.62:span(s,e,.606*w,-.12*w,.026*w,.029*w,8 if rr()<.62 else 4)
    if broken or rr()<.125:
     for h in range(rtc.randint(4,11)):
      q=p+x*u(-.59,.59)*l+z*u(-.61,.61)*w
      rail.box(q+y*u(-.39,.39),x,y,z,u(.08,.33),u(.7,2.3)*w,u(.16,.5),pick([1,6,5,0]))
    if rr()<.073:
     for h in range(rtc.randint(2,5)):
      q=p+x*u(-.63,.63)+z*u(-.61,.61)*w
      rail.rod(q,q+y*u(1,3.5),u(.024,.08),7)
   elif kind=='race':
    span(s,e,0,0,w,.46*w,pick([1,3,4,6,0,7]))
    for k in (-1,1):
     span(s,e,k*w*.57,0,.15*w,.59*w,6 if k==1 else 4)
    if i%3==0:rail.box(p,x,y,z,.18,w*.86,1.91*w,0)
    if i%7==0:rail.box(p+z*w*.66,x,y,z,.11,.058,.053,8)
    if i%5!=0:span(s,e,1.62*w,.04*w,.057*w,.067*w,6)
   else:
    span(s,e,0,0,w,w*.84,pick([4,6,7,1]))
    if i%6==0:rail.box(p,x,y,z,w*1.3,w*1.7,w*3,0)
 rail.flush()
def construct():
 hoop=axis(19,10.3)
 main=[(-170,-82),(-81,-37),(-32,-7),(-5,8),(11,13),(32,41),(44,105),(116,124),(142,204)]
 wheel(tracks,'赤道升降环 / broken elevator',hoop,78.4,-.5,1.02,main,1,'artery')
 wheel(tracks,'外缘 / transfer rails',hoop,82.76,-.35,.26,[(-170,-38),(-33,-15),(-9,5),(26,66),(71,93),(99,107),(144,206)],91,'race')
 wheel(tracks,'余弦 / whisper',hoop,83.76,-.36,.063,[(-159,-41),(-27,1),(29,103),(116,128),(139,190)],6,'wire')
 wheel(tracks,'悬索 / decay orbit',hoop,73.5,-.67,.126,[(-143,-16),(-11,4),(41,61),(66,79),(96,132),(167,210)],41,'wire')
 wheel(tracks,'夜线 / transit',axis(19,14),51.2,-2.31,.82,[(-184,-22),(49,112),(129,157)],28,'race')
 wheel(tracks,'复线 / transit',axis(19,14),50.96,-3.61,.21,[(-178,-13),(56,101),(112,132)],11,'race')
