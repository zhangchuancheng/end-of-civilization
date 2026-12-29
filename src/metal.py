from __main__ import *
from optics import Graph
def plated(name,base,mt,rough,depth,amber=0):
 g=Graph(name,(*base,1));f=g.f;v=g.v
 co=g.n('TexCoord').outputs['Object']
 stripe=g.n('TexImage',{0:v('SCALE',co,.064)},image=armor,projection='BOX',projection_blend=.08,interpolation='Linear')
 r,glow,blue=g.n('SeparateColor',{0:stripe.outputs[0]}).outputs[:3]
 age=g.noise(co,.52,7,.632,.44).outputs[0]
 soot=g.noise(co,5.6,4,.63).outputs[0]
 fine=g.n('TexImage',{0:v('SCALE',co,.395)},image=armor,projection='BOX',projection_blend=.095,interpolation='Linear')
 micro,refl,signal=g.n('SeparateColor',{0:fine.outputs[0]}).outputs[:3]
 bright=f('MULTIPLY_ADD',glow,1.95,.08)
 bright=f('MULTIPLY',bright,f('MULTIPLY_ADD',refl,.239,.882))
 bright=f('MULTIPLY',bright,f('MULTIPLY_ADD',age,1.64,.17))
 hue=g.mix(f('MULTIPLY_ADD',age,2.8,-1.45,True),(*base,1),(base[0]*1.36,base[1]*.8,base[2]*.6,1))
 pos=g.n('NewGeometry').outputs['Position']
 heat=v('DOT_PRODUCT',v('NORMALIZE',v('SUBTRACT',C,pos)),g.n('NewGeometry').outputs['Normal'])
 burn=f('MULTIPLY_ADD',f('ADD',age,heat),1.75,-1.05,True)
 patina=g.mix(burn,hue,(base[0]*.51,base[1]*.33,base[2]*.28,1))
 col=v('SCALE',patina,bright)
 bump=g.n('Bump',{'Height':f('MULTIPLY_ADD',micro,.116,f('MULTIPLY_ADD',soot,.13,r)),'Strength':.52,'Distance':depth}).outputs[0]
 rs=f('MULTIPLY_ADD',soot,.36,rough-.155)
 p=g.n('BsdfPrincipled',{'Base Color':col,'Roughness':rs,'Metallic':mt,'Normal':bump,'Emission Color':(1,.27,.065,1),'Emission Strength':f('MULTIPLY_ADD',blue,amber,f('MULTIPLY',signal,amber*.36))})
 return g.done(p.outputs[0])
def simple(name,base,mt,rs,lum=0):
 g=Graph(name,(*base,1))
 if lum:return g.emission((*base,1),lum)
 return g.done(g.n('BsdfPrincipled',{'Base Color':(*base,1),'Metallic':mt,'Roughness':rs}).outputs[0])
armor=b.data.images.load(str(work/'armor.png'));armor.colorspace_settings.name='Non-Color'
mats=[
 plated('01 • Carbon ceramic',(.061,.084,.111),.71,.39,.062,1.6),
 plated('02 • Steel blue',(.161,.205,.26),.68,.335,.076,2.8),
 plated('03 • Bleached ceramic',(.415,.431,.422),.57,.34,.066,1.9),
 plated('04 • Ash titanium',(.266,.275,.3),.72,.41,.085),
 plated('05 • Coated copper',(.39,.183,.058),.76,.34,.06),
 plated('06 • Graphite',(.042,.052,.068),.57,.43,.027),
 plated('07 • Cold alloy',(.26,.315,.35),.7,.31,.021),
 simple('08 • Tarnish',(.21,.125,.073),.63,.42),
 simple('09 • Decay heat',(1,.169,.032),0,0,5.8),
 simple('10 • Frost',(.36,.66,1),0,0,1.9),
 simple('11 • Scalded core',(1,.49,.102),0,0,7.6)
]
class Batch:
 # Group the modular pieces by function. Keep all origins at world centre for physical material scale.
 def __init__(self,label,col):
  self.name=label;self.col=col;self.v=[];self.f=[];self.m=[];self.i=0
 def flush(self):
  if not self.f:return
  self.i+=1
  n=self.name+'   /   %02d'%self.i
  m=b.data.meshes.new(n)
  m.from_pydata(self.v,[],self.f);m.update()
  for mat in mats:m.materials.append(mat)
  m.polygons.foreach_set('material_index',np.asarray(self.m,np.int32))
  self.v=[];self.f=[];self.m=[]
  ob=obj(n,m,self.col)
  if self.name.startswith(('外层','内层','赤道','星港','子午线','龙骨','浮岛')):
   bev=ob.modifiers.new('Specular edges','BEVEL')
   bev.limit_method='ANGLE';bev.angle_limit=.59;bev.width=.017 if self.name.startswith(('外层','内层','龙骨')) else .0064
   bev.segments=2;bev.use_clamp_overlap=True;bev.harden_normals=True
  return ob
 def add(self,p,q,i):
  if len(self.v)>190000:self.flush()
  j=len(self.v);self.v.extend(p);self.v.extend(q)
  k=len(p);self.f.extend([tuple(range(j+k-1,j-1,-1)),tuple(range(j+k,j+2*k))])
  self.f.extend((j+h-1 if h else j+k-1,j+h,j+k+h,j+k+h-1 if h else j+2*k-1) for h in range(k))
  self.m.extend([i]*(2+k))
 def box(self,p,x,y,z,w,d,h,i):
  rx=x*(w*.5);ry=y*(d*.5);rz=z*(h*.5)
  self.add([p-rx-ry-rz,p+rx-ry-rz,p+rx+ry-rz,p-rx+ry-rz],[p-rx-ry+rz,p+rx-ry+rz,p+rx+ry+rz,p-rx+ry+rz],i)
 def rod(self,p,q,w,i,d=None):
  z=q-p;l=z.length
  if l<.0001:return
  z.normalize();x=z.orthogonal().normalized();y=z.cross(x)
  self.box((p+q)*.5,x,y,z,w,d or w,l,i)
 def cylinder(self,p,x,y,z,r,h,i,k=16):
  c=p-z*(h*.5);l=[c+x*(r*cos(j*tau/k))+y*(r*sin(j*tau/k)) for j in range(k)]
  self.add(l,[a+z*h for a in l],i)
 def slab(self,p,x,y,z,w,d,h,i,cut):
  rx=w/2;ry=d/2;c=min(cut,rx*.92,ry*.92)
  a=[(-rx+c,-ry),(rx-c,-ry),(rx,-ry+c),(rx,ry-c),(rx-c,ry),(-rx+c,ry),(-rx,ry-c),(-rx,-ry+c)]
  l=[p+x*u+y*v-z*(h*.5) for u,v in a]
  self.add(l,[b+z*h for b in l],i)
def axis(tilt,dep):
 rot=Matrix.Rotation(-rad(tilt),3,'Y')@Matrix.Rotation(rad(dep),3,'X')
 return [rot@V(u) for u in [(1,0,0),(0,-1,0),(0,0,1)]]
def tangent(axes,ang,lat=0):
 x,y,z=axes
 n=sin(ang)*x+cos(ang)*y
 return cos(ang)*x-sin(ang)*y,z*cos(lat)-n*sin(lat),n*cos(lat)+z*sin(lat)
def project(p):
 return p.x*180/(p.y+180),p.z*180/(p.y+180)
