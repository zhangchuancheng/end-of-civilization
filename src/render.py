"""Check the self-contained edited .blend. With --preview, render using its normal preview scale."""
import bpy, time, sys
from pathlib import Path
t=time.time()
def say(*a):
 print('---',round(time.time()-t,1),*a,flush=True)
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX'
p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
say('Devices',[(d.name,d.type,d.use) for d in p.devices])
scene=bpy.context.scene
r=scene.render
say(scene.name, r.resolution_x, r.resolution_y, r.image_settings.color_depth,'bit',r.engine,scene.cycles.device,scene.cycles.samples,'Max spp')
for im in bpy.data.images:
 if im.source!='FILE' or im.type=='RENDER_RESULT':continue
 say('Texture',im.name,im.size[:],im.colorspace_settings.name, 'packed',bool(im.packed_file))
 assert im.packed_file and im.size[0]>=4096
say('Scene',len(scene.objects),'objects',len(bpy.data.materials),'materials')
for c in bpy.data.collections:
 say('   ',c.name,len(c.objects))
assert r.resolution_x==65536 and r.resolution_y==32768 and not r.use_border
assert 0<r.resolution_percentage<=10
say('Default preview percent',r.resolution_percentage)
assert r.image_settings.color_depth=='16'
assert scene.camera and scene.compositing_node_group
dg=bpy.context.evaluated_depsgraph_get()
say('Evaluated',scene.statistics(bpy.context.view_layer))
if '--preview' in sys.argv:
 r.filepath='//work/preview-render.png'
 bpy.ops.render.render(write_still=True)
 say('FILE',r.filepath,Path(bpy.path.abspath(r.filepath)).stat().st_size)
