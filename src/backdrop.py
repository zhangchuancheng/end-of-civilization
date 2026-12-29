"""Refresh only the sky in the packed scene."""
from pathlib import Path
import bpy as b, sys, math, time, gc
from mathutils import Vector as V
import numpy as np
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'src'))
work=root/'work'
import star
star.skymap=lambda: b.data.images.get('天鹅座   /   deep-field HDR')
ob=b.data.objects.get('星际尘埃   /   beyond the ecliptic')
old=ob.data.materials[0]
ob.data.materials[0]=star.field()
b.data.materials.remove(old)
s=b.context.scene
print(s.statistics(b.context.view_layer),flush=True)
if '--save' in sys.argv:
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(root/'文明的尽头.blend'),compress=True)
else:
 p=b.context.preferences.addons['cycles'].preferences
 p.compute_device_type='OPTIX';p.refresh_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 s.render.resolution_percentage=100;s.render.resolution_x=2304;s.render.resolution_y=1152;s.cycles.samples=8
 s.render.image_settings.color_depth='8'
 s.render.filepath=str(work/(sys.argv[-1]+'.png'))
 b.ops.render.render(write_still=True)

