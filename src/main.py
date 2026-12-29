"""Civilization's End • scene construction and native Cycles render"""
import bpy as b, sys, os, math, random, time, argparse, gc
from mathutils import Vector as V, Matrix
from math import pi, tau, sin, cos, sqrt, atan2, exp, floor, radians as rad
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'src'))
work=root/'work'
args=argparse.ArgumentParser()
args.add_argument('--size',type=int,default=1400)
args.add_argument('--samples',type=int,default=5)
args.add_argument('--detail',type=int,default=1)
args.add_argument('--tag',default='test')
args.add_argument('--only',default='')
args.add_argument('--save',action='store_true')
args.add_argument('--build',action='store_true')
args.add_argument('--crop',type=float,nargs=4)
a=args.parse_args(sys.argv[sys.argv.index('--')+1:])
tic=time.time()
def log(*s):print('***',round(time.time()-tic,2),*s,flush=True)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
def coll(n):
 c=b.data.collections.new(n);S.collection.children.link(c);return c
observatory=coll('00   /   暮光观测站   •   Camera & lights')
sol=coll('01   /   红巨星   •   Photosphere')
cage=coll('02   /   拾光阵列   •   Dyson superstructure')
skel=coll('03   /   肋骨   •   Exposed skeleton')
tracks=coll('04   /   环星轨道   •   Orbital arteries')
harbors=coll('05   /   静默港   •   Arcologies')
ruins=coll('06   /   解体   •   Debris fields')
void=coll('07   /   星海   •   Dust and deep sky')
def obj(name,data,col,loc=(0,0,0)):
 ob=b.data.objects.new(name,data);col.objects.link(ob);ob.location=loc;return ob
def noshadow(o):
 o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_volume_scatter=False
C=V((-14,0,4))
eye=V((0,-180,0))
R=42.8
Rs=24.3
cam=obj('远征 / survey • 32.4 mm',b.data.cameras.new('Gate • 2:1'),observatory,eye)
cam.data.lens=29.55;cam.data.shift_y=.012;cam.data.shift_x=-.012;cam.data.sensor_width=36;cam.data.clip_start=.05;cam.data.clip_end=2000
cam.rotation_euler=(pi/2,0,0)
S.camera=cam
def light(name,typ,loc,color,power,size=0,aim=C):
 l=b.data.lights.new(name,typ);l.color=color;l.energy=power
 if typ=='SUN':l.angle=size
 elif typ=='AREA':l.shape='DISK';l.size=size
 else:l.shadow_soft_size=size
 o=obj(name,l,observatory,loc);o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
 return o
world=b.data.worlds.new('Reflected infinity');world.use_nodes=True;S.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.063,.09,.144,1)
light('01 / Light well','POINT',C,(1,.286,.064),1680000,13.8)
light('02 / Pale remnant','SUN',(70,-38,110),(.625,.843,1),1.61,.25)
light('03 / Eclipse','SUN',(-40,63,27),(1,.39,.159),3.7,.18)
light('04 / Cold reflection','AREA',(-120,-30,20),(.406,.701,1),19800,66)
def setup():
 S.render.engine='CYCLES'
 prefs=b.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for d in prefs.devices:d.use=d.type=='OPTIX'
 S.cycles.device='GPU';S.cycles.samples=a.samples;S.cycles.max_bounces=4;S.cycles.glossy_bounces=2;S.cycles.diffuse_bounces=2
 S.cycles.transmission_bounces=3;S.cycles.transparent_max_bounces=8
 S.cycles.sample_clamp_indirect=4;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.009;S.cycles.adaptive_min_samples=min(a.samples,24)
 S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=False;S.cycles.denoising_prefilter='ACCURATE';S.cycles.denoising_quality='HIGH'
 S.cycles.use_auto_tile=True;S.cycles.tile_size=2048;S.cycles.pixel_filter_type='BLACKMAN_HARRIS'
 S.cycles.filter_width=1.32
 S.render.compositor_device='CPU'
 S.render.resolution_x=a.size;S.render.resolution_y=a.size//2;S.render.resolution_percentage=100
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='16' if a.size>3000 else '8'
 S.render.filepath=str(work/(a.tag+'.png'));S.render.use_file_extension=True
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=0
 if a.crop:
  r=S.render;r.use_border=True;r.use_crop_to_border=True
  r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=a.crop
setup()
from optics import *
from star import solar
solar()
log('Solar atmosphere')
if a.only!='star':
 from structure import shell
 shell()
 log('Dyson')
 from ports import ports
 ports()
 from wreckage import debris
 debris()
 from orbit import construct
 construct()
 from viaduct import details
 from port_fittings import fittings
 details()
 fittings()
 log('Outer rings')
 if (root/'src/probe.py').exists():
  from probe import build_probe
  o=build_probe();o.location=V((58,-90,-22))+V((-29,0,11))
  o.scale=(.5,)*3
  o.rotation_euler=(o.location-eye).to_track_quat('Y','Z').to_euler()
  log('Visitor')
composite()
gc.collect()
log('geometry',sum(len(x.vertices) for x in b.data.meshes),'points',sum(len(x.polygons) for x in b.data.meshes),'polygons',len(b.data.objects),'objects')
if a.save:
 b.context.preferences.filepaths.save_version=0
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.overlay.show_overlays=False;space.clip_end=2000;space.clip_start=.05
   space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=20
   space.shading.color_type='MATERIAL';space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
   space.shading.show_specular_highlight=True
 if a.size==65536:
  S.render.resolution_percentage=6
  S.cycles.denoising_use_gpu=True
  S['巨幅渲染']='原幅 65536 × 32768。常规预览 6%。原幅通过 src/atlas.py 分区渲染。'
 S.name='文明的尽头   /   LAST LIGHT'
 S.render.filepath='//文明的尽头.png'
 S['艺术设定']='昔日的环星港已沉寂了几百万年。一台人类探测器第一次抵达这里。'
 S['画幅']='2:1   •   Cycles   •   AgX'
 for ob in b.data.objects:
  ob.select_set(False)
 far=b.data.objects.get('星际尘埃   /   beyond the ecliptic')
 if far:far.display_type='WIRE';far.hide_select=True
 b.ops.file.pack_all()
 b.ops.wm.save_as_mainfile(filepath=str(root/'文明的尽头.blend'),compress=True)
 log('saved')
if not a.build:
 b.ops.render.render(write_still=True)
 log('done')
