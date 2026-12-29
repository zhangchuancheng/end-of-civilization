from __main__ import *
class Graph:
 def __init__(self,name,color=(.19,.21,.24,1)):
  self.m=b.data.materials.new(name);self.m.diffuse_color=color
  self.m.use_nodes=True;self.m.cycles.emission_sampling='NONE';self.t=self.m.node_tree;self.t.nodes.clear()
 def n(self,typ,inputs={},**kw):
  n=self.t.nodes.new('ShaderNode'+typ)
  for k,v in kw.items():setattr(n,k,v)
  for k,v in inputs.items():self.put(n,k,v)
  return n
 def put(self,n,k,v):
  if isinstance(v,b.types.NodeSocket):self.t.links.new(v,n.inputs[k])
  elif v is not None:n.inputs[k].default_value=v
 def f(self,op,x,y=0,z=0,cl=False):
  return self.n('Math',{0:x,1:y,2:z},operation=op,use_clamp=cl).outputs[0]
 def v(self,op,x,y=None):
  return self.n('VectorMath',{0:x,3 if op=='SCALE' else 1:y},operation=op).outputs[1 if op in ('LENGTH','DOT_PRODUCT','DISTANCE') else 0]
 def mix(self,x,a,b,mode='MIX'):
  return self.n('MixRGB',{0:x,1:a,2:b},blend_type=mode).outputs[0]
 def ramp(self,x,L,interp='LINEAR'):
  n=self.n('ValToRGB',{0:x})
  r=n.color_ramp;r.interpolation=interp;r.elements.remove(r.elements[1])
  for i,(p,c) in enumerate(L):
   e=r.elements.new(p) if i else r.elements[0];e.position=p;e.color=(*c,1)
  return n.outputs[0]
 def noise(self,x,s,d=5,r=.55,w=0):
  return self.n('TexNoise',{0:x,'Scale':s,'Detail':d,'Roughness':r,'Distortion':w})
 def emission(self,c,strength=1):
  return self.done(self.n('Emission',{0:c,1:strength}).outputs[0])
 def done(self,sh):
  out=self.n('OutputMaterial',{0:sh})
  seen={}
  def rank(n,d):
   if seen.get(n,-1)>=d:return
   seen[n]=d
   for p in n.inputs:
    for l in p.links:rank(l.from_node,d+1)
  rank(out,0);rows={}
  for n,d in seen.items():
   n.location=(-330*d,rows.get(d,0));rows[d]=n.location.y-(700 if n.type in ('TEX_NOISE','TEX_VORONOI','BSDF_PRINCIPLED') else 360)
  return self.m
def mesh(name,col,p,faces,mat,smooth=False):
 m=b.data.meshes.new(name);m.from_pydata(p,[],faces,shade_flat=not smooth)
 m.materials.append(mat);m.update()
 return obj(name,m,col)
def composite():
 t=b.data.node_groups.new('Optical bench   /   临界辉光','CompositorNodeTree')
 S.compositing_node_group=t
 t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 rl=t.nodes.new('CompositorNodeRLayers')
 out=t.nodes.new('NodeGroupOutput')
 def bloom(im,x,size,thr,strength):
  g=t.nodes.new('CompositorNodeGlare');g.location=(x,0)
  g.inputs['Type'].default_value='Fog Glow'
  g.inputs['Quality'].default_value='High'
  for k,v in [('Threshold',thr),('Strength',strength),('Size',size),('Smoothness',.42)]:g.inputs[k].default_value=v
  t.links.new(im,g.inputs[0])
  return g.outputs[0]
 im=bloom(rl.outputs[0],300,.118,1.38,.22)
 im=bloom(im,650,.56,1.97,.105)
 gl=t.nodes.new('CompositorNodeGlare');gl.location=(1000,0)
 for k,v in [('Type','Streaks'),('Quality','High'),('Threshold',13.),('Strength',.093),('Streaks',6),('Streaks Angle',.24),('Iterations',3),('Color Modulation',.023),('Fade',.915)]:gl.inputs[k].default_value=v
 t.links.new(im,gl.inputs[0]);im=gl.outputs[0]
 out.location=(1740,0)
 sat=t.nodes.new('CompositorNodeHueSat');sat.location=(1360,0);sat.inputs['Saturation'].default_value=1.009
 t.links.new(im,sat.inputs[0]);t.links.new(sat.outputs[0],out.inputs[0])
def skymap():
 path=work/'sky10.npy'
 dst=work/'sky10-celestial.exr'
 if not dst.exists() and not path.exists():raise FileNotFoundError('Run src/sky.py first to create the sky field')
 if not dst.exists() or (path.is_file() and dst.stat().st_mtime<path.stat().st_mtime):
  im=np.load(str(path),mmap_mode='r')
  h,w=im.shape[:2]
  buf=np.empty((h,w,4),np.float32);buf[:,:,:3]=im[::-1];buf[:,:,3]=1
  bm=b.data.images.new('Cetus • source',width=w,height=h,float_buffer=True,alpha=False)
  bm.pixels.foreach_set(buf.reshape(-1));bm.update()
  t=b.data.scenes.new('Radiance cache')
  t.render.image_settings.file_format='OPEN_EXR';t.render.image_settings.color_mode='RGB'
  t.render.image_settings.color_depth='16';t.render.image_settings.exr_codec='ZIP'
  bm.save_render(str(dst),scene=t)
  b.data.scenes.remove(t)
  b.data.images.remove(bm);del im,buf
 img=b.data.images.load(str(dst))
 img.name='天鹅座   /   deep-field HDR'
 return img
