from __main__ import *
from optics import *
def photosphere():
 g=Graph('Helios   /   沸腾光球',(1,.14,.023,1));v=g.v;f=g.f
 p=g.n('TexCoord').outputs['Generated']
 q=v('ADD',p,v('SCALE',g.noise(p,4,4,.47,.42).outputs['Color'],.235))
 u=v('ADD',q,v('SCALE',g.noise(q,14,3,.48,.43).outputs['Color'],.061))
 m=g.noise(u,5.6,6,.59,.27).outputs[0]
 s=g.noise(u,31,5,.6,.21).outputs[0]
 h=g.noise(u,107,3,.56,.14).outputs[0]
 vein=g.n('TexVoronoi',{0:u,'Scale':26,'Randomness':1.},feature='DISTANCE_TO_EDGE').outputs[0]
 cell=g.n('TexVoronoi',{0:q,'Scale':208},feature='DISTANCE_TO_EDGE').outputs[0]
 # Displaced overlapping streams of superheated gas
 x=f('MULTIPLY_ADD',m,.58,f('MULTIPLY_ADD',s,.36,f('MULTIPLY',h,.26)))
 x=f('ADD',x,f('MULTIPLY_ADD',f('POWER',vein,.46),.135,-.236))
 x=f('ADD',x,f('MULTIPLY',cell,.17))
 gran=g.noise(p,478,2,.55,.04).outputs[0]
 x=f('ADD',x,f('MULTIPLY_ADD',gran,.192,-.104))
 convection=g.noise(v('ADD',p,v('SCALE',g.noise(p,147,2,.47).outputs[1],.0032)),1590,2,.54,.09).outputs[0]
 x=f('ADD',x,f('MULTIPLY_ADD',convection,.127,-.064))
 c=g.ramp(x,[(.235,(.19,.003,.001)),(.333,(.39,.016,.0006)),(.427,(1.14,.087,.00024)),(.517,(3.19,.62,.005)),(.61,(9.74,3.69,.11)),(.69,(26,12.87,.85)),(.795,(40,16.4,3.4))])
 fac=g.n('LayerWeight').outputs['Facing']
 edge=f('POWER',fac,3.6)
 c=v('ADD',c,v('SCALE',(8,3.67,.33),f('MULTIPLY',edge,f('MULTIPLY',h,2))))
 return g.emission(c)
def field():
 g=Graph('Scattered light   /   恒星风与远星',(0.012,.018,.036,1));v=g.v;f=g.f
 p=g.n('TexCoord').outputs['Window']
 sky=skymap()
 if sky:back=g.n('TexImage',{0:p},image=sky,interpolation='Linear').outputs[0]
 else:back=(.0025,.005,.012)
 xy=v('SUBTRACT',p,(.4481574,.51248148,0));xy=v('MULTIPLY',xy,(219.28934,109.64467,0))
 d=v('LENGTH',xy);dr=v('NORMALIZE',xy)
 direction=v('ADD',dr,v('SCALE',xy,.0022))
 macro=g.noise(xy,.074,7,.585,.38).outputs[0]
 qi=v('ADD',direction,v('SCALE',g.noise(xy,.058,5,.48,.17).outputs[1],.129))
 w=g.noise(qi,10.0,5,.57,.33).outputs[0]
 eddy=g.noise(qi,47,5,.57,.23).outputs[0]
 dust=g.noise(v('ADD',direction,v('SCALE',xy,.0026)),128,4,.61,.28).outputs[0]
 fract=f('MULTIPLY',f('POWER',f('MULTIPLY',macro,2),2.6),f('POWER',f('MULTIPLY',w,2),3.1))
 fract=f('MULTIPLY',fract,f('MULTIPLY',f('POWER',f('MULTIPLY',eddy,2),1.5),f('MULTIPLY',dust,1.98)))
 def fade(scale):
  return f('EXPONENT',f('MULTIPLY',f('MAXIMUM',f('SUBTRACT',d,24.6),0),-1/scale))
 x=f('MULTIPLY',fade(8.2),f('MULTIPLY_ADD',fract,.15,.11))
 y=f('MULTIPLY',fade(17),f('MULTIPLY_ADD',macro,.13,.03))
 c=v('ADD',v('SCALE',(1,.123,.032),x),v('SCALE',(1,.243,.073),y))
 c=v('ADD',c,v('SCALE',(2.64,.49,.056),f('MULTIPLY',fade(1.46),f('MULTIPLY_ADD',fract,.84,.6))))
 c=v('ADD',c,v('SCALE',(8,2.9,.12),fade(.45)))
 from nebula import pillar
 back=pillar(g,p,back)
 # Three fine scales of suspended gas and distant single-pixel stars supplement the sky survey.
 dustgrain=g.noise(xy,32,3,.61).outputs[0]
 back=v('SCALE',back,f('MULTIPLY_ADD',dustgrain,.45,1.676))
 pin=g.n('TexVoronoi',{0:xy,'Scale':9.0},voronoi_dimensions='2D')
 length=f('POWER',f('MULTIPLY_ADD',pin.outputs['Distance'],-9.42,1,True),3)
 red=g.n('SeparateColor',{0:pin.outputs['Color']}).outputs[0]
 flux=f('MULTIPLY',f('POWER',red,12),length)
 micro=v('SCALE',(.164,.192,.236),flux)
 return g.emission(v('ADD',back,v('ADD',micro,c)))
def flares():
 rng=random.Random(701);rr=rng.random;u=rng.uniform
 verts=[];faces=[];co=[]
 # Magnetically confined plasma. Curves are tapered, with a common shear per group.
 z=(eye-C).normalized();x=V((1,0,0));x=(x-z*x.dot(z)).normalized();y=z.cross(x)
 def arc(phi,h,w,tilt,spin,freq,ph,mag):
  j=len(verts);ns=int(44+26*h)
  for k in range(ns+1):
   t=k/ns;en=sin(pi*t);angle=phi+w*(.5-.5*cos(t*pi)-.5)+tilt*en
   angle+=.0019*sin(t*freq+ph)+.0015*sin(t*freq*3+ph*.34)
   r=Rs-.27+h*en*(1+.034*sin(t*freq+ph)+.018*cos(t*freq*3+ph*.64))
   width=mag*(1.08-.58*en)*(.84+.19*sin(t*freq*2))
   normal=x*cos(angle)+y*sin(angle)
   mid=C+normal*r+z*(spin*en+sin(ph)*1.8)
   side=normal*w*(en+.12)*Rs-z.cross(normal)*(h*cos(t*pi)+tilt*Rs*cos(pi*t))
   side.normalize()
   verts.extend([tuple(mid-side*width),tuple(mid+side*width)])
   if k>0:
    m=j+k*2;faces.append((m-2,m-1,m+1,m))
    co.append((.816+.108*sin(t*14+ph)+.067*sin(t*47+ph)+.121*rr())*(1.19-.58*en))
 for deg,h,w,dr,n in [(13,6.32,.296,.052,102),(9,3.82,.16,.034,46),(4,1.83,.20,-.05,40),(49,7.45,.38,-.083,85),(61,2.7,.19,-.079,70),(100,1.9,.25,.031,50),(125,3,.29,.08,40),(302,2.3,.21,.05,64),(338,4.97,.28,.055,85),(331,2,.2,-.06,46),(251,3.9,.21,.13,53)]:
  for j in range(int(n*1.45) if a.detail else int(n*.3)):
   e=rr()**1.28
   arc(rad(deg)+u(-.013,.013),h*(.68+.34*e),w*(.81+.22*e)+u(-.02,.02),dr+u(-.018,.018),u(-1.8,2.6),u(8,22),u(0,7),u(.00069,.0058))
 for j in range(1100 if a.detail else 450):
  arc(u(0,tau),.38+1.92*rr()**5,u(.012,.106),u(-.045,.06),u(-1,1),u(5,13),u(0,6),u(.002,.011))
 g=Graph('Prominence   /   磁弧',(1,.27,.014,1))
 att=g.n('Attribute',attribute_name='Temp').outputs['Fac']
 col=g.ramp(att,[(.12,(.8,.055,.008)),(.74,(4.2,.36,.031)),(1,(14,3,.11))])
 mat=g.emission(col)
 o=mesh('Magnetic flux   /   日珥束',sol,verts,faces,mat);noshadow(o)
 o.data.attributes.new('Temp','FLOAT','FACE').data.foreach_set('value',np.asarray(co,np.float32))
def solar():
 b.ops.mesh.primitive_uv_sphere_add(segments=768,ring_count=384,radius=Rs,location=C)
 o=b.context.object;o.name='坍缩前夜   /   Helios'
 for c in o.users_collection:c.objects.unlink(o)
 sol.objects.link(o);noshadow(o)
 o.data.materials.append(photosphere());o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
 far=mesh('星际尘埃   /   beyond the ecliptic',void,[(-480,400,-260),(480,400,-260),(480,400,260),(-480,400,260)],[(0,1,2,3)],field())
 noshadow(far)
 flares()
 veil()

def veil():
 g=Graph('Atmosphere   /   Bow shock');f=g.f;v=g.v
 p=g.n('TexCoord').outputs['Window']
 xy=v('SUBTRACT',p,(.4481574,.51248148,0));xy=v('MULTIPLY',xy,(219.28934,109.64467,0))
 r=v('LENGTH',xy);dr=v('NORMALIZE',xy)
 q=v('ADD',dr,v('SCALE',xy,.00097))
 haze=g.noise(xy,.052,7,.62,.24).outputs[0]
 ray=g.noise(q,15,6,.55,.145).outputs[0]
 striae=g.noise(q,67,3,.58,.07).outputs[0]
 lanes=f('POWER',f('MULTIPLY',2.,ray),4.9)
 lanes=f('MULTIPLY',lanes,f('MULTIPLY_ADD',striae,.96,.44))
 fade=f('EXPONENT',f('MULTIPLY',r,-.057))
 base=f('MULTIPLY',f('MULTIPLY_ADD',lanes,.034,.073),f('MULTIPLY',fade,f('POWER',f('MULTIPLY',haze,2),2)))
 hot=v('SCALE',(1,.257,.067),base)
 h=v('MULTIPLY',v('SUBTRACT',xy,(-46,7,0)),(.64,.52,0))
 cold=f('MULTIPLY',f('EXPONENT',f('MULTIPLY',v('LENGTH',h),-.088)),f('MULTIPLY',.015,f('POWER',f('MULTIPLY',2,haze),2.3)))
 light=g.n('Emission',{0:v('ADD',hot,v('SCALE',(.31,.664,1),cold))})
 mat=g.done(g.n('AddShader',{0:g.n('BsdfTransparent').outputs[0],1:light.outputs[0]}).outputs[0])
 ob=mesh('日球层  /  interplanetary dust',void,[(-96,-82,-60),(96,-82,-60),(96,-82,60),(-96,-82,60)],[(0,1,2,3)],mat)
 ob.display_type='WIRE';ob.hide_select=True;noshadow(ob)
