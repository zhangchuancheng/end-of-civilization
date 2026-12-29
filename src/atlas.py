"""Native 65536x32768 render. Blender background; render the global optical pass once, then padded sectors."""
from pathlib import Path
import bpy as b, time, sys, os, math
from mathutils import Vector as V
import argparse
args=argparse.ArgumentParser()
args.add_argument('--halo',action='store_true')
args.add_argument('--begin',type=int,default=0)
args.add_argument('--end',type=int,default=128)
args.add_argument('--test',action='store_true')
args.add_argument('--cols',type=int,nargs='+')
args.add_argument('--samples',type=int,default=80)
args.add_argument('--sub',type=int,default=0)
a=args.parse_args(sys.argv[sys.argv.index('--')+1:])
base=Path(__file__).resolve().parent.parent
work=base/'work'
dst=work/'negative';dst.mkdir(exist_ok=True)
sys.path.insert(0,str(base/'src'))
from optics import Graph
tic=time.time()
def say(*x):print('##',round(time.time()-tic,2),*x,flush=True)
scene=b.context.scene;r=scene.render;cy=scene.cycles
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='OPTIX'
say('GPU',[(dev.type,dev.name) for dev in pref.devices if dev.use])
cy.device='GPU';cy.use_denoising=True;cy.denoising_use_gpu=True;cy.denoiser='OPENIMAGEDENOISE'
cy.denoising_quality='HIGH';cy.denoising_prefilter='ACCURATE'
cy.use_auto_tile=False
cy.max_bounces=3;cy.diffuse_bounces=1;cy.glossy_bounces=2
r.resolution_percentage=100;r.use_persistent_data=not a.halo
r.compositor_device='CPU'
size=65536;side=4096;pad=80;nx=size//side;ny=nx//2
halo=work/'lens.exr'
def generate_optics():
 # Store only radiance scattered by the optics: no direct scene pixels.
 t=scene.compositing_node_group
 src=next(n for n in t.nodes if n.bl_idname=='CompositorNodeRLayers')
 sat=next(n for n in t.nodes if n.bl_idname=='CompositorNodeHueSat')
 out=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput')
 glow=sat.inputs[0].links[0].from_socket
 m=t.nodes.new('ShaderNodeMix');m.data_type='RGBA';m.blend_type='SUBTRACT';m.clamp_result=False
 m.inputs[0].default_value=1
 t.links.new(glow,m.inputs[6]);t.links.new(src.outputs[0],m.inputs[7]);t.links.new(m.outputs[2],out.inputs[0])
 r.resolution_x=5120;r.resolution_y=2560;cy.samples=48
 r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP'
 r.filepath=str(halo)
 b.ops.render.render(write_still=True)
 say('Optical radiance',halo.stat().st_size)
def insert_lens():
 # The common PSF spans multiple sectors. Accumulate it *before* display conversion.
 t=scene.compositing_node_group
 src=next(n for n in t.nodes if n.bl_idname=='CompositorNodeRLayers')
 sat=next(n for n in t.nodes if n.bl_idname=='CompositorNodeHueSat')
 t.links.new(src.outputs[0],sat.inputs[0])
 for n in list(t.nodes):
  if n.bl_idname=='CompositorNodeGlare':t.nodes.remove(n)
 g=Graph('Optical glow / additive incident field')
 uv=g.n('TexCoord').outputs['Window']
 tex=g.n('TexImage',{0:uv},image=b.data.images.load(str(halo)),interpolation='Linear',extension='EXTEND')
 lum=g.n('Emission',{0:tex.outputs[0]})
 mat=g.done(g.n('AddShader',{0:g.n('BsdfTransparent').outputs[0],1:lum.outputs[0]}).outputs[0])
 me=b.data.meshes.new('Front gate');me.from_pydata([(-5,-176,-3),(5,-176,-3),(5,-176,3),(-5,-176,3)],[],[(0,1,2,3)])
 me.materials.append(mat);me.update()
 ob=b.data.objects.new('PSF',me);scene.collection.objects.link(ob)
 ob.visible_shadow=ob.visible_glossy=ob.visible_diffuse=ob.visible_transmission=ob.visible_volume_scatter=False
def sectors():
 insert_lens()
 r.resolution_x=size;r.resolution_y=size//2;r.use_border=True;r.use_crop_to_border=True
 r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB';r.image_settings.compression=15
 cy.samples=a.samples;cy.adaptive_min_samples=8;cy.adaptive_threshold=.018
 for i in (a.cols or range(a.begin,a.end)):
  x=i%nx;y=i//nx
  target=dst/('%02d_%02d.png'%(x,y))
  if a.test:target=work/('trial_%02d_%02d.png'%(x,y))
  elif target.is_file():continue
  x0=max(0,x*side-pad);x1=min(size,(x+1)*side+pad)
  y0=max(0,y*side-pad);y1=min(size//2,(y+1)*side+pad)
  if a.sub:
   x0+=side//2;y0+=side//2
   x1=x0+a.sub;y1=y0+a.sub
  r.border_min_x=x0/size;r.border_max_x=x1/size
  r.border_min_y=1-y1/(size//2);r.border_max_y=1-y0/(size//2)
  r.filepath=str(target.with_suffix('.writing.png'))
  say('START',i,x,y,x0,x1,y0,y1)
  ts=time.time()
  b.ops.render.render(write_still=True)
  temp=Path(r.filepath)
  with open(temp,'rb') as f:
   f.seek(16);xt=int.from_bytes(f.read(4),'big');yt=int.from_bytes(f.read(4),'big')
   assert xt==x1-x0 and yt==y1-y0 and f.read(1)==b'\x10',(xt,yt)
  os.replace(temp,target)
  say('DONE',i,x,y,round(time.time()-ts,2),'sec',target.stat().st_size)
if a.halo:generate_optics()
else:sectors()
