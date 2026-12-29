"""Format calibrated, padded, 16-bit Cycles sectors without changing their colour values.
First phase is resumable while Blender is running. Final phase emits a single tiled
lossless BigTIFF and a separate on-demand browser cache.
"""
from pathlib import Path
import os,sys,math,time,json,gc
import numpy as np
root=Path(__file__).resolve().parent.parent;work=root/'work'
os.chdir(root)
sys.path.insert(0,str(work/'vips'))
os.environ['TEMP']=os.environ['TMP']=str(work)
os.environ['VIPS_CONCURRENCY']='8' if '--final' in sys.argv else '3'
import pyvips as v
v.cache_set_max(0)
v.cache_set_max_mem(128<<20)
s=4096;pad=80;edge=512
nx,ny=16,8
stage=work/'plates';stage.mkdir(exist_ok=True)
source=work/'negative'
def say(*x):print(time.strftime('%H:%M:%S'),*x,flush=True)
def read(f):
 x,y=map(int,f.stem.split('_'))
 im=v.Image.new_from_file(str(f),access='sequential',fail_on='error')
 assert (im.width,im.height,im.bands,im.format)==(s+pad*(1+(x>0 and x<nx-1)),s+pad*(1+(y>0 and y<ny-1)),3,'ushort')
 return im.crop(0 if x==0 else pad,0 if y==0 else pad,s,s)
def wrap(f):
 out=stage/(f.stem+'.tif')
 if out.exists() and out.stat().st_mtime>f.stat().st_mtime:return
 tmp=out.with_suffix('.tmp.tif')
 img=read(f).copy_memory()
 img.tiffsave(str(tmp),tile=True,tile_width=edge,tile_height=edge,compression='deflate',predictor='horizontal',level=3)
 proof=v.Image.new_from_file(str(tmp))
 assert (img!=proof).max()==0,f
 del proof;gc.collect()
 os.replace(tmp,out)
 say('Plate',out.stem,out.stat().st_size,'lossless roundtrip')
def export():
 files=[stage/f'{x:02d}_{y:02d}.tif' for y in range(ny) for x in range(nx)]
 assert all(f.exists() for f in files)
 whole=v.Image.arrayjoin([v.Image.new_from_file(str(f)) for f in files],across=nx)
 say('Assembling',whole)
 assert whole.width==65536 and whole.height==32768
 out=root/'文明的尽头·65536×32768.tif'
 if not out.exists():
  dest=work/'master.writing.tif'
  whole.tiffsave(str(dest),tile=True,tile_width=edge,tile_height=edge,compression='deflate',
                 predictor='horizontal',level=4,bigtiff=True,xres=300/25.4,yres=300/25.4,resunit='inch')
  proof=v.Image.new_from_file(str(dest))
  say('BigTIFF',proof,dest.stat().st_size)
  assert proof.width==whole.width and proof.height==whole.height and proof.format=='ushort'
  for i,f in enumerate(files):
   block=proof.crop((i%nx)*s,(i//nx)*s,s,s)
   assert (block!=v.Image.new_from_file(str(f))).max()==0,(i,f)
   if i%16==15:say('Verified through sector',i)
  del block,proof;gc.collect()
  os.replace(dest,out)
  say('Master verified',out.stat().st_size)
 if not (root/'tiles'/'info.js').exists():
  master=v.Image.new_from_file(str(out),access='sequential')
  disp=(master/257.0).rint().cast('uchar').copy(interpretation='srgb')
  disp.dzsave(str(work/'atlas'),suffix='.jpg[Q=98,subsample-mode=off]',depth='onetile',
              overlap=0,tile_size=512,skip_blanks=-1,region_shrink='mean')
  stack=work/'atlas_files'
  for L in range(8):
   names={f'{x}_{y}.jpg' for x in range(2**L) for y in range(max(1,2**L//2))}
   assert names=={p.name for p in (stack/str(L)).glob('*.jpg')},L
   say('Pyramid',L,len(names))
  (stack/'info.js').write_text('window.ATLAS='+json.dumps(dict(width=65536,height=32768,tile=edge,maxLevel=7))+';\n',encoding='utf-8')
  assert not (root/'tiles').exists()
  stack.rename(root/'tiles')
 from_tiles=[v.Image.new_from_file(str(root/'tiles'/'3'/f'{x}_{y}.jpg')) for y in range(4) for x in range(8)]
 v.Image.arrayjoin(from_tiles,across=8).resize(.5625).jpegsave(str(work/'preview.jpg'),Q=97,subsample_mode='off')
 say('Done.')
if __name__=='__main__':
 if '--final' in sys.argv:export()
 else:
  while True:
   fs=list(sorted(source.glob('??_??.png')))
   for f in fs:wrap(f)
   if '--watch' not in sys.argv or len(fs)==128:break
   time.sleep(12)
