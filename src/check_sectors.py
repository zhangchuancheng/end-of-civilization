"""Confirm the registration of adjacent Cycles passes using their untrimmed overlap."""
from pathlib import Path
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'work'/'vips'))
os.environ['VIPS_CONCURRENCY']='2'
os.environ['TMP']=os.environ['TEMP']=str(root/'work')
import pyvips as v
v.cache_set_max(0)
folder=root/'work'/'negative'
def edges(f):
 x,y=map(int,f.stem.split('_'))
 im=v.Image.new_from_file(str(f),access='sequential')
 assert im.width==(4176 if x in (0,15) else 4256)
 assert im.height==(4176 if y in (0,7) else 4256)
 assert im.bands==3 and im.format=='ushort'
 raw=np.frombuffer(im.write_to_memory(),np.uint16).reshape(im.height,im.width,3)
 def band(axis,j):
  sl=raw if axis==0 else raw.transpose(1,0,2)
  return sl[j-16:j+16,::4,:].copy()
 return (x,y),(band(1,80),band(1,im.width-80),band(0,80),band(0,im.height-80))
def compare(a,b):
 # Return disagreement in equivalent 8-bit code values, before any display conversion.
 vals=np.abs(a.astype(np.int32)-b)/257
 return vals.mean(),np.percentile(vals,99.5)
if __name__=='__main__':
 files=list(folder.glob('??_??.png'))
 with ThreadPoolExecutor(3) as pool:cache=dict(pool.map(edges,files))
 rows=[]
 for (x,y),ar in cache.items():
  if (x+1,y) in cache:rows.append((*compare(ar[1],cache[x+1,y][0]),x,y,'→'))
  if (x,y+1) in cache:rows.append((*compare(ar[3],cache[x,y+1][2]),x,y,'v'))
 print('Sectors:',len(cache),'Shared edges:',len(rows))
 if rows:
  print('Mean abs. error in 8-bit values:',round(sum(i[0] for i in rows)/len(rows),4))
  for mean,worst,x,y,t in sorted(rows,reverse=True)[:12]:print(f'{x:02d} {y:02d} {t}   {mean:.4f}     P99.5 {worst:.4f}')

