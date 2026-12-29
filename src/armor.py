"""Procedural maintenance districts for a shattered orbital collector.
4096², seamless linear data. R relief, G panel reflectance, B points of light.
"""
from pathlib import Path
from math import sin, cos, pi
import random
import numpy as np
from PIL import Image, ImageDraw
import sys

N=4096
dest=Path(__file__).resolve().parent.parent/'work'
rng=random.Random(3064872)
u=rng.random
ri=rng.randint
ch=rng.choice

class Plate:
    """Local coordinate system for quarters of a mechanical district."""
    def __init__(self,w,h,mat=(1,0,0,1,0,0)):
        self.w,self.h,self.mat = w,h,mat
    def xy(self,x,y):
        a,b,c,d,e,f=self.mat
        return (a*x+b*y+e,c*x+d*y+f)
    def part(self,x,y,w,h,rotate=0):
        a,b,c,d,_,_=self.mat
        rotate%=4
        if rotate==0: return Plate(w,h,(a,b,c,d,*self.xy(x,y)))
        if rotate==1: return Plate(h,w,(b,-a,d,-c,*self.xy(x+w-1,y)))
        if rotate==2: return Plate(w,h,(-a,-b,-c,-d,*self.xy(x+w-1,y+h-1)))
        return Plate(h,w,(-b,a,-d,c,*self.xy(x,y+h-1)))
    def inner(self,i): return self.part(i,i,self.w-i*2,self.h-i*2)
    def along(self):
        if self.w<self.h:return self.part(0,0,self.w,self.h,ch([1,3]))
        return self.part(0,0,self.w,self.h,ch([0,2]))
    def box(self,x,y,w,h):
        x0,y0=self.xy(x,y)
        x1,y1=self.xy(x+w-1,y+h-1)
        return min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)
    def rect(self,x,y,w,h,t):
        if min(w,h)>0:draw.rectangle(self.box(x,y,w,h),t)
    def base(self,t):self.rect(0,0,self.w,self.h,t)
    def path(self,coords,t,b=1):
        draw.line([self.xy(*p) for p in coords], t,width=b)
    def dot(self,x,y,r,t):
        draw.ellipse(self.box(x-r,y-r,2*r+1,2*r+1),t)
    def plate(self,clips,t):
        a,b,c,d=clips
        x=self.w-1
        y=self.h-1
        draw.polygon([self.xy(*p) for p in ((a,0),(x-b,0),(x,b),(x,y-c),(x-c,y),(d,y),(0,y-d),(0,a))],t)

def tin(h,l,glow=0):
    return (max(0,min(255,int(h))),max(0,min(255,int(l))),max(0,min(255,int(glow))))

def divs(n,minimum,maximum,sym=0.0):
    if n<minimum*2:
        yield 0,n
        return
    if u()<sym:
        count=max(2,round(n/ri(minimum,maximum)))
        for i in range(count):
            yield n*i//count,n*(i+1)//count-n*i//count
    else:
        pos=0
        while pos<n:
            length=ri(minimum,maximum)
            if n-pos-length<minimum:length=n-pos
            yield pos,length
            pos+=length

def chamfer(p,cl,h,l,b=4):
    p.plate(cl,tin(h-33,l-38))
    if b>2:p.inner(1).plate(cl,tin(h-12,l+36))
    p.inner(b).plate([max(0,c-b//2) for c in cl],tin(h,l))

def lamps(p,x,y,w,rows=1,count=0):
    stride=ch([4,6,8,12,9])
    length=ch([2,3,5,6])
    spark=u()**2
    for row in range(rows):
        for off in range(1,w-stride,stride):
            if u()<.13:continue
            v=int(ri(110,255)*(u()<.07+spark*.68))
            p.rect(x+off,y+row*4,min(stride-1,length),2,(92,112 if v else 63,v))

def rivets(p,x,y,w,step,height):
    for i in range(x,x+w,step):
        p.rect(i,y,3,3,(height-32,58,0))
        p.rect(i,y,2,2,(height+14,155,0))

def iris(p,h,l):
    r=min(p.w,p.h)//2-3
    if r<9:return
    cx,cy=p.w//2,p.h//2
    for dr,t in [(0,tin(h-50,43)),(2,tin(h+8,l+25)),(3,tin(h,l-13)),(r//6+2,tin(h-35,51)),(r//6+3,tin(h-21,87)),(r//4+2,tin(h-70,19)),(r//4+4,tin(h-48,57))]:
        if r-dr>0:p.dot(cx,cy,r-dr,t)
    n=ch([6,8,10,12])
    for i in range(n):
        angle=pi*2*i/n
        dx,dy=r*cos(angle),r*sin(angle)
        x=cx+round(dx*.86)
        y=cy+round(dy*.86)
        p.dot(x,y,1,tin(h-20,28))
        p.path([(cx+dx*.4,cy+dy*.4),(cx+dx*.64,cy+dy*.64)],tin(h-64,34),max(1,r//12))
    for ratio,t in [(.45,tin(h-43,36)),(.40,tin(h-10,l+24)),(.36,tin(h+4,l)),(.26,tin(h-25,47)),(.20,tin(h-7,l-25))]:
        p.dot(cx,cy,int(r*ratio),t)

def fins(p,h,l):
    p=p.along()
    w,d=p.w,p.h
    p.base(tin(h-41,37))
    spacing=ch([3,5,6,7,8,12])
    for x in range(2,w-spacing+1,spacing):
        p.rect(x,2,spacing-1,d-4,tin(h-22,l-17))
        p.rect(x,2,spacing//2,d-4,tin(h-9,l+18))
    for y in range(10,d-5,15):
        p.rect(1,y,w-2,2,tin(h,l+10))
    if w>70 and u()<.4:lamps(p,4,d-3,w-8)

def conduit(p,h,l):
    """Low-floored service bed with asymmetric elbows and pipe saddles."""
    p=p.along()
    w,d=p.w,p.h
    p.base(tin(h-42,38))
    if d<8:
        p.rect(1,2,w-2,2,tin(h-10,l))
        return
    shift=ri(0,min(w//5,d//3))
    split=ri(w//4,w//2)
    thick=ch([3,5,5,7,10,12])
    for y in range(2+thick//2,d-1-thick//2-shift,thick+ch([1,2,3])):
        x=split+y//3
        coords=[(2,y),(x,y),(x+shift,y+shift),(w-3,y+shift)]
        v=l+ri(-46,26)
        p.path(coords,tin(h-14,v-29),thick)
        p.path(coords,tin(h-4,v-8),max(1,thick*2//3))
        p.path(coords,tin(h,v+27),max(1,thick//3))
    for x in range(ri(5,22),w-6,ri(35,81)):
        if x>split-2 and x<split+d//3+shift+4:continue
        p.rect(x,1,5,d-2,tin(h-8,l-30))
        p.rect(x,2,3,d-4,tin(h+15,l+16))
        for y in (2,d-5):p.rect(x,y,2,2,tin(h+18,92))
    if w>62 and u()<.25:
        lamps(p,w//3,2,w//2)

def units(p,h,l):
    """Field of interlocking instrumentation, active around a few sockets only."""
    p=p.along()
    w,d=p.w,p.h
    p.base(tin(h-48,39))
    unit=min(ri(18,38),d)
    for y,dy in divs(d,max(7,unit//2),max(8,unit),.24):
        for x,dx in divs(w,max(10,unit//2),max(12,unit+11),.13):
            if u()<.09:continue
            k=ri(h-26,h+25)
            v=ri(l-37,l+47)
            s=p.part(x+1,y+1,dx-2,dy-2).along()
            a,b=s.w,s.h
            if b<4:continue
            s.base(tin(k-16,v-15))
            s.inner(1).base(tin(k,v))
            if b<8:continue
            branch=u()
            if branch<.14:fins(s.inner(2),k,v)
            elif branch<.24:conduit(s.inner(1),k,v)
            elif branch<.30 and b>25:iris(s,k,v)
            elif branch<.63:
                s.rect(2,2,max(2,a//3),b-4,tin(k+8,v+24))
                s.rect(a//2,2,a//2-2,2,tin(k-18,55))
                if b>10 and u()<.32:lamps(s,a//2,5,a//2,1)
            elif branch<.87:
                for off in range(3,b-3,4):s.rect(3,off,a//2,2,tin(k-12,v-36))

def bridge(p,h,l):
    p=p.along()
    w,d=p.w,p.h
    if d<18 or w<45:return conduit(p,h,l)
    p.base(tin(h-42,31))
    for x,dx in divs(w,23,52,.52):
        r=p.part(x+1,3,dx-2,d-6)
        if u()<.7:units(r,h-15,l-30)
        else:fins(r,h-20,l-15)
    nc=max(1,round(d/50))
    for x in range(5,w-10,max(20,min(d,44))):
        dx=min(w-1,x+max(20,min(d,44)))
        cross=u()<.5
        for row in range(nc):
            y=3+row*(d-7)//nc
            dy=3+(row+1)*(d-7)//nc
            p.path([(x,y),(dx,dy)],tin(h,l-4),5)
            p.path([(x,y),(dx,dy)],tin(h+9,l+29),2)
            if cross:p.path([(x,dy),(dx,y)],tin(h+5,l+8),3)
    for row in range(1,nc):
        y=2+row*(d-7)//nc
        p.rect(1,y,w-2,5,tin(h+7,l))
        p.rect(1,y,w-2,1,tin(h+15,l+33))
        rivets(p,4,y,w-10,20,h)
    for y in (1,d-5):
        p.rect(2,y,w-4,4,tin(h,l))
        p.rect(2,y,w-4,1,tin(h+7,l+22))
        rivets(p,4,y,w-10,20,h)
    if u()<.45:lamps(p,8,6,w-16)

def panel(p,h,l):
    p=p.along()
    w,d=p.w,p.h
    if d<29 or w<58:
        return ch([conduit,fins,units,units])(p,h-17,l-21)
    p.base(tin(h-39,41))
    if d>75:
        for rot in range(4):
            r=p.part(0,0,w,d,rot)
            units(r.part(0,0,d//3,d//3),h-41,l-39)
    p=p.inner(ri(1,3))
    w,d=p.w,p.h
    cl=[ch([0,0,2,3,5,7,min(ri(13,43),d//3)]) for _ in range(4)]
    if u()<.3:cl[0]=d//4
    chamfer(p,cl,h,l,ch([1,2,3]))
    x,y=cl[0]+4,5
    if u()<.65:rivets(p,x,y,w-x-cl[1]-9,ri(20,39),h)
    if u()<.36:p.rect(x,d-6,max(8,w//3),1,tin(h-13,l-42))
    if u()<.54:
        xx=w-cl[2]-ri(13,24)
        for i in (0,5,10):p.rect(xx+i,d-ri(9,12),3,6,tin(h-14,l-53))
    if u()<.31:
        p.rect(x,10,w-cl[1]-12-x,2,tin(h-21,l-57))
        p.rect(x+1,11,min(55,w-cl[1]-12-x),1,tin(h+2,l+31))
    if d<51:return
    if u()<.32:
        cx=max(12,cl[3]+4)
        run=ri(18,max(18,w//4))
        p.rect(cx,d-14,run,6,tin(h-16,69))
        lamps(p,cx,d-12,run)
    if d<67:return
    k=u()
    if k<.13:
        a=min(ri(40,102),d//2)
        iris(p.part(w//2-a//2,d//2-a//2,a,a),h,l)
    elif k<.38:
        a=ri(18,max(18,w//2))
        b=ri(12,max(12,d//4))
        c=ri(17,max(17,w-23-a))
        ch([fins,conduit,units])(p.part(c,ri(14,max(14,d-15-b)),a,b),h-7,l-8)
    elif k<.54:
        for i in range(ri(1,3)):
            h0=d//2-i*4
            x0=w//3
            p.path([(x0-12,h0-10),(x0,h0-10),(x0+10,h0),(w*3//4,h0)],tin(h-10,l-29),2)
    if d>98 and u()<.66:
        z=ri(8,24)
        slot=ri(34,max(34,d-43))
        r=p.part(1,slot,z,z)
        r.base(tin(h-32,43))
        r.inner(2).base(tin(h-8,l-16))
        r.rect(3,z//2,z-6,3,tin(h+7,l+10))
    # Alignment marks, pad-eyes and tiny identifiers on the larger doors.
    if d>85 and w>124:
        q=random.Random(repr(p.mat))
        x=cl[1]+12
        y=d-cl[3]-12
        if q.random()<.55:
            paint=tin(h+1,max(56,l+q.choice([60,72,-63,-72])))
            p.rect(w-x-18,9,18,2,paint)
            p.rect(w-x-1,10,1,11,paint)
            for i in range(6):
                p.rect(w-x-18+i*2,13,1,q.randint(1,4),paint)
        if q.random()<.44 and w>162:
            xx=w//2-12
            for i in range(q.randint(2,6)):
                p.path([(xx+i*4,9),(xx+3+i*4,5)],tin(h,l+48),2)
        if q.random()<.32:
            for dx in (14,w-22):
                p.rect(dx,d//2-5,7,18,tin(h-20,l-62))
                p.rect(dx+1,d//2-4,5,16,tin(h-13,l-31))
                p.rect(dx+2,d//2-2,3,12,tin(h+6,l+29))

def subdivide(p,h,l):
    p=p.along()
    w,d=p.w,p.h
    if d<45:
        ch([units,conduit,bridge,fins])(p,h-20,l-21)
        return
    if (d<ri(98,250) and w<ri(186,420)) or (d>125 and w<430 and u()<.18):
        panel(p,h,l)
        return
    s=ri(w//3,w*2//3)
    gutter=ch([1,1,2,3,5,8,ri(12,28)])
    gutter=min(s-18,w-s-18,gutter)
    p.rect(s,0,gutter,d,tin(h-56,45))
    if gutter>=7:
        ch([units,conduit,bridge])(p.part(s,0,gutter,d),h-18,l-16)
    for x,dx in [(0,s),(s+gutter,w-s-gutter)]:
        r=p.part(x,0,dx,d)
        if min(r.w,r.h)<190 and u()<.10:
            ch([units,units,bridge,conduit,fins])(r,ri(75,144),l-26)
        else:subdivide(r,ri(135,206),max(76,min(214,l+ri(-21,21))))

def district(p):
    p=p.along()
    w,d=p.w,p.h
    p.base(tin(56,44))
    if d<182 and (d<110 or u()<.43):
        spine(p)
        return
    p=p.inner(3)
    w,d=p.w,p.h
    h=ri(134,193)
    l=ch([104,116,132,140,145,149,155,162,172,177,193])+ri(-10,10)
    r=u()
    if r<.12:
        ch([units,bridge,conduit])(p,ri(71,128),l-29)
        return
    if r<.53:
        # Rail with separate service and thermal return lines.
        gap=ri(22,d//4+9)
        spine(p.part(0,0,w,gap))
        p=p.part(0,gap+3,w,d-gap-3)
    subdivide(p,h,l)

def spine(p):
    p=p.along()
    w,d=p.w,p.h
    p.base(tin(44,33))
    if d<32:
        return ch([conduit,bridge,fins,units])(p,127,123)
    # Continuous ledges set the scale against smaller independent modules.
    p.rect(0,1,w,4,(143,160,0))
    p.rect(0,d-6,w,3,(141,126,0))
    if d>77:
        conduit(p.part(1,6,w-2,16),113,91)
        p=p.part(0,23,w,d-23)
        d-=23
    for x,dx in divs(w,55,242,.46):
        ch([conduit,units,units,bridge,fins])(p.part(x,5,dx-1,d-12),ri(82,130),ri(92,148))
    for x in range(ri(18,79),w-27,ri(86,220)):
        dx=ri(8,19)
        r=p.part(x,0,dx,d)
        r.base(tin(170,126))
        r.rect(2,4,dx-4,d-8,tin(154,81))
        r.rect(3,5,dx-6,d-10,tin(183,146))
        for y in (2,d-7):r.rect(1,y,dx-2,5,tin(196,174))

def material():
    # Latitudinal blocks share several common structural axes.
    for x,dx in divs(N,322,755):
        g=ch([10,18,29,47,69,112,164])
        spine(Plate(N,N).part(x,0,g,N))
        for y,dy in divs(N,224,673):
            p=Plate(N,N).part(x+g,y,dx-g,dy,ri(0,3))
            if u()<.69:district(p)
            else:
                p=p.along()
                g0=ri(25,92)
                spine(p.part(0,0,g0,p.h))
                district(p.part(g0,0,p.w-g0,p.h))

def blur(a):
    t=(np.roll(a,1,0)+2*a+np.roll(a,-1,0))*.25
    return (np.roll(t,1,1)+2*t+np.roll(t,-1,1))*.25

def noise(r,n,m):
    src=r.standard_normal((m,n),dtype=np.float32)
    x=np.arange(N,dtype=np.float32)*n/N
    y=np.arange(N,dtype=np.float32)*m/N
    i=x.astype(int);j=y.astype(int)
    x%=1;y%=1
    x=x*x*(3-2*x)
    y=(y*y*(3-2*y))[:,None]
    rows=(1-x)*src[:,i]+x*src[:,(i+1)%n]
    return (1-y)*rows[j,:]+y*rows[(j+1)%m,:]

def bake():
    src=np.asarray(im)
    data=np.empty_like(src)
    r=np.random.default_rng(7762)
    h=np.array(src[:,:,0],np.float32)
    t=blur(h)
    # Raised highlights are built into the reflectance data, not the relief.
    l=np.array(src[:,:,1],np.float32)
    l+=np.clip((h-t)*.79,-17,26)
    l+=5*noise(r,8,12)+5*noise(r,31,48)+3*noise(r,104,179)
    l+=4*noise(r,109,938)+3*noise(r,3,2047)
    l+=r.standard_normal((N,N),dtype=np.float32)*2.9
    # Periodic pitting around worn edges with a few broader clusters.
    attack=noise(r,21,19)*.64+noise(r,98,117)*.47+noise(r,469,448)*.34
    attack+=noise(r,1089,1131)*.20 + r.standard_normal((N,N),dtype=np.float32)*.15
    attack+=np.clip((h-t)*.013,0,.55)
    pits=np.clip((attack-.88)*1.65,0,1)
    l+=-44*pits-5*attack
    h-=13*pits
    t=blur(h)
    l+=127-l.mean()
    data[:,:,0]=np.clip(.20*h+.53*t+.27*blur(t),0,255)
    data[:,:,1]=np.clip(blur(l)*.21+.79*l,0,255)
    data[:,:,2]=src[:,:,2]
    return np.roll(data,(313,771),axis=(0,1))

if __name__=='__main__':
    im=Image.new('RGB',(N,N),(37,47,0))
    draw=ImageDraw.Draw(im)
    material()
    a=bake()
    for i,name in enumerate('RGB'):
        t=a[:,:,i]
        print(name, t.min(),round(t.mean(),2),t.max(),round((t>0).mean(),6), flush=True)
    final=dest/('armor_candidate.png' if '--candidate' in sys.argv else 'armor.png')
    Image.fromarray(a).save(final,compress_level=3)
    if '--proof' in sys.argv:
        # Direct numerical preview under an oblique light.
        l=a[:,:,1].astype(np.float32)
        z=a[:,:,0].astype(np.float32)
        dx=(np.roll(z,1,1)-np.roll(z,-1,1))*.021
        dy=(np.roll(z,1,0)-np.roll(z,-1,0))*.021
        shade=l*(.36+np.clip((.50+.72*dx-.50*dy)/(1+dx**2+dy**2)**.5,0,1)) + a[:,:,2]
        Image.fromarray(np.clip(shade,0,255).astype(np.uint8)).resize((1024,1024)).save(dest/'armor_proof.png')
        Image.fromarray(np.clip(shade[200:1224,200:1224],0,255).astype(np.uint8)).save(dest/'armor_macro.png')

