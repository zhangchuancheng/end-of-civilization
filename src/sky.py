"""Generate linear RGB radiance for a rectilinear 2:1 camera backplate.

    python src/sky.py --preview
    python src/sky.py --width 2048 --out work/sky-test.npy --preview

The NPY is float32 (height, width, 3) with the origin at upper left.
The optional PNG is a preview only. Load the NPY before tone mapping.
"""
from __future__ import annotations
import argparse
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SEED = 602345
F = np.float32
RNG = np.random.default_rng(SEED)
# A toroidal lattice shared by all octaves. Phase and direction change each time.
LATTICE = (RNG.standard_normal((1024, 1024), dtype=F) * 1.28).ravel()
PHASE = RNG.uniform(32, 980, (120, 16, 2)).astype(F)
ANGLE = RNG.uniform(0, np.pi * 2, (120, 16)).astype(F)
CS = np.cos(ANGLE)
SN = np.sin(ANGLE)


def field(p, q, seed, scale, n, decay=.57, stretch=1.0):
    """Band-limited turbulence, with independently rotated octave bases."""
    f = F(scale)
    a = F(1)
    acc = F(0)
    energy = 0
    p = p * F(stretch)
    for k in range(n):
        c = CS[seed, k] * f
        s = SN[seed, k] * f
        x = p*c - q*s + PHASE[seed, k, 0]
        y = p*s + q*c + PHASE[seed, k, 1]
        ix = np.floor(x).astype(np.int32)
        iy = np.floor(y).astype(np.int32)
        x -= ix
        y -= iy
        x *= x*(3-2*x)
        y *= y*(3-2*y)
        j = (iy & 1023) << 10
        jy = (j + 1024) & 1048575
        i = ix & 1023
        ix = (i + 1) & 1023
        b = LATTICE[j+i]*(1-x) + LATTICE[j+ix]*x
        t = LATTICE[jy+i]*(1-x) + LATTICE[jy+ix]*x
        acc = acc + a * (b + y*(t-b))
        energy += a*a
        a *= F(decay)
        f *= F(2.051)
    return acc / np.sqrt(energy)


def bell(t):
    return np.exp(-t*t)


def light(n):
    return np.exp(np.clip(n, -4, 1.75))


def sky_tile(u, v):
    d = v - (.825 - .735*u + .021*np.sin(8.5*u))
    s = 2*u - d*.36
    # Broad overlapping strata give different parallax and colour to the dust.
    haze = field(s,d, 1, 3.5, 6, .54)
    wind = field(s,d, 2, 5.4, 7, .55, .70)
    p = s + .035*haze
    q = d + .033*wind
    smoke = field(p,q, 3, 10., 8, .59, .69)
    veil = field(p,q, 4, 8., 8, .6)
    x = p + .013*veil
    y = q + .010*smoke
    lace = field(x,y, 5, 31., 7, .62, .64)
    soot = field(x,y, 6, 17., 8, .62, .8)
    grain = field(x,y, 7, 128., 5, .68)
    # Less distorted foreground wisps cut through the soft, flowing sheets.
    # Two optical depths prevent the fine structure from following a single warp.
    drift = field(s+.003*veil,d+.003*smoke, 8, 25., 8, .72, .61)
    dust = field(s+.0025*drift,d+.004*lace, 9, 52., 7, .75, .66)
    frost = field(s,d, 10, 394., 4, .78, .79)
    fine = .61*dust+.23*frost+.39*drift
    ribbon = q + .012*soot + .006*lace
    taper = bell((s-1.03)/.855)
    outer = bell((d+.01*smoke)/.238) * taper
    band = bell(q/.126) * taper
    spine = bell(ribbon/.057) * taper
    # Smooth light in the dark quadrants and a little scattered light at the ship.
    back = (.80 + .28*bell((u-.56)/.47)*bell((v-.49)/.57))*light(.12*haze+.05*wind)
    blue = bell((u-.785)/.153)*bell((v-.706)/.197)*light(.20*haze+.14*wind+.055*veil)
    # Distant unresolved stars behind the dust lanes.
    disk = (.52*outer + 1.35*band + 1.2*spine)*light(.3*smoke+.07*grain+.10*lace+.16*fine)
    # Absorbing dust is concentrated on one side, with occasional holes.
    tau = (.13*outer+.53*band+1.6*bell((ribbon-.018)/.030)*taper)
    tau *= light(.63*veil+.54*soot+.20*lace+.065*grain+.26*drift-.23*fine)
    trans = np.exp(-tau)
    # Blue reflection nebulae and warm emission fronts, at separate depths.
    cloud = light(.56*smoke+.32*lace+.24*veil+.075*grain+.23*fine)
    reflection = cloud*(.28*outer+.61*band+.84*bell((q+.055)/.051)*taper)
    reflection *= (.13+.87*trans)
    copper = (1-trans)*(.24*band+.84*spine)*light(.21*smoke-.33*soot+.09*grain)
    filaments = bell((soot+.5*lace+.45*veil)/.42)
    copper *= (.76+.49*filaments)*light(.14*fine+.1*drift)
    knots = bell((drift+.12*grain+.07*soot)/.255)*light(.49*dust+.59*lace)
    copper += .56*knots*band*(.35+.65*trans)*light(.27*smoke)
    # A very thin, cool rim along the brighter compressed sheets.
    mist = bell((ribbon+.067)/.018)*taper*light(.64*lace+.21*smoke+.12*grain+.21*fine)
    mist += .70*knots*outer*(.32+.68*trans)
    rgb = np.empty((*d.shape,3), F)
    for i, values in enumerate([
        (.00118,.0025,.0073,.0048,.028,.0043),
        (.00191,.0054,.0100,.0090,.014,.0064),
        (.00365,.0099,.0145,.0151,.007,.0097),
    ]):
        b,b2,k,c,w,h = values
        rgb[...,i] = back*b + blue*b2 + (disk*trans)*k + reflection*c + copper*w + mist*h
    abundance = (1.0+5.5*band+4.3*spine+.95*outer) * (.28+.72*trans)
    abundance *= light(.37*smoke+.28*lace+.11*grain)
    return rgb, abundance


def star_catalogue(density):
    """Sample star centres from disk luminosity and compact stellar associations."""
    h,w = density.shape
    r = np.random.default_rng(SEED+121)
    n = 192000
    diffuse_count = n
    total = density.ravel().cumsum(dtype=np.float64)
    ids = np.searchsorted(total, r.random(n)*total[-1])
    x = (ids%w + r.random(n))/w
    y = (ids//w + r.random(n))/h
    # Loosely bound associations, with a bright core and a much thinner halo.
    stars = [np.stack([x,y])]
    for i in range(78):
        u = r.uniform(.085,.941)
        v = .825-.735*u + r.normal(0,.115)
        radius = np.exp(r.uniform(-6.47,-3.95))
        z = r.normal(size=(2,r.integers(85,640)))
        z *= radius*r.lognormal(0,.68,size=z.shape[1])
        z[0] = z[0]*.5 + u
        z[1] += v
        stars.append(z)
    x,y = np.hstack(stars)
    n = x.size
    flux = np.minimum(86.,.021 * np.exp(r.exponential(.95,n)))
    # Foreground stars and the much dimmer, more distant disk.
    flux *= r.lognormal(-.58,.52,n)
    flux *= np.where(np.arange(n) < diffuse_count,1.04,.82)
    flux *= (1-.92*bell((x-.43)/.187)*bell((y-.46)/.371))
    # Colour varies with effective temperature. The central white population dominates.
    temp = np.clip(r.normal(-.28,.88,n),-2,2)
    colour = np.stack([np.interp(temp,[-2,-.6,0,1,2],[.46,.78,1,1.25,1.48]),
                       np.interp(temp,[-2,-.6,0,1,2],[.70,.94,1,.87,.64]),
                       np.interp(temp,[-2,-.6,0,1,2],[1.72,1.26,1,.57,.27])],axis=1)
    keep = (x>=0)&(x<1)&(y>=0)&(y<1)
    return x[keep]*w-.5, y[keep]*h-.5, flux[keep], colour[keep]


def add_stars(rgb, density):
    h,w = density.shape
    x,y,flux,colour = star_catalogue(density)
    # Integrated flux is specified in 8K pixel units. Preserve it on downsampling.
    scale = w/8192.
    def draw(keep, width, weight):
        if not np.any(keep):
            return
        xx = x[keep]
        yy = y[keep]
        energy = (flux[keep,None] * colour[keep] * (weight*scale*scale)).astype(F)
        sigma = np.sqrt((width*scale)**2+.35**2)
        radius = int(np.ceil(np.max(sigma)*3.1))
        off = np.arange(-radius,radius+1)
        def axis(a):
            grid = np.floor(a+.5).astype(int)[:,None] + off
            z = np.exp(-.5*((grid-a[:,None])/np.asarray(sigma).reshape(-1,1))**2)
            z /= z.sum(axis=1,keepdims=True)
            return grid,z.astype(F)
        xi,wx = axis(xx)
        yi,wy = axis(yy)
        for k in range(len(off)):
            xx = xi
            yy = yi[:,k,None]
            valid = (xx>=0)&(xx<w)&(yy>=0)&(yy<h)
            rad = energy[:,None,:]*(wx*wy[:,k,None])[:,:,None]
            np.add.at(rgb.reshape(-1,3), (yy*w+xx)[valid], rad[valid])
    for lo,hi in [(0,.075),(.075,.65),(.65,6.),(6.,np.inf)]:
        mask = (flux>=lo)&(flux<hi)
        draw(mask,.365+.295*np.log1p(1.5*flux[mask]),.86)
    draw(flux>.26,2.60,.15)
    draw(flux>2.0,6.80,.25)
    draw(flux>7.0,16.,.26)


def generate(width, height, jobs):
    rgb = np.empty((height,width,3),F)
    density = np.empty((height,width),F)
    def tile(pair):
        i,j = pair
        sy,sx = slice(i,i+192),slice(j,j+384)
        u = (np.arange(j,min(j+384,width),dtype=F)[None,:]+.5)/width
        v = (np.arange(i,min(i+192,height),dtype=F)[:,None]+.5)/height
        rgb[sy,sx],density[sy,sx] = sky_tile(u,v)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(tile, ((i,j) for i in range(0,height,192) for j in range(0,width,384))))
    print('Diffuse 99/99.9/100 percentiles:',np.percentile(rgb[::4,::4],[99,99.9,100]),flush=True)
    add_stars(rgb,density)
    return rgb


def preview(rgb,path):
    from PIL import Image
    h,w = rgb.shape[:2]
    factor = max(1, w//2048)
    a = rgb[:h//factor*factor,:w//factor*factor].reshape(h//factor,factor,w//factor,factor,3)
    a = a.mean((1,3))
    a = a/(1+a)
    srgb = np.where(a<=.0031308,12.92*a,1.055*a**(1/2.4)-.055)
    Image.fromarray(np.rint(srgb*255).astype('uint8')).save(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width',type=int,default=10240)
    parser.add_argument('--height',type=int)
    parser.add_argument('--jobs',type=int,default=6)
    parser.add_argument('--out',type=Path,default=ROOT/'work'/'sky10.npy')
    parser.add_argument('--preview',action='store_true')
    args = parser.parse_args()
    start = time.perf_counter()
    sky = generate(args.width,args.height or args.width//2,args.jobs)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    np.save(args.out,sky)
    if args.preview:
        preview(sky,args.out.with_suffix('.png'))
    print(args.out,sky.shape,sky.dtype,sky.min(),sky.max(),round(time.perf_counter()-start,1))
