"""Cygnus ridge. Emission fronts and attenuation by cold gas in the background shader."""
def pillar(g,uv,back):
 v=g.v;f=g.f
 def grad(a,m,b):
  return f('MULTIPLY_ADD',a,m,b)
 def mul(*args):
  a=args[0]
  for b in args[1:]:a=f('MULTIPLY',a,b)
  return a
 def plus(*args):
  a=args[0]
  for b in args[1:]:a=f('ADD',a,b)
  return a
 def bell(u):
  return f('EXPONENT',mul(u,u,-1.))
 def pool(x,y,rx,ry):
  z=v('MULTIPLY',v('SUBTRACT',uv,(x,y,0)),(1/rx,1/ry,0))
  return f('EXPONENT',mul(-1.,v('DOT_PRODUCT',z,z)))
 def cloud(c,rate,steps,decay):
  return g.noise(c,rate,steps,decay,.13)
 xy=v('MULTIPLY',uv,(2.,1.,0))
 A=cloud(xy,3.82,7,.56)
 warp=v('ADD',xy,v('SCALE',A.outputs['Color'],.238))
 B=cloud(warp,9.43,8,.565)
 sw=v('ADD',warp,v('SCALE',B.outputs['Color'],.071))
 C=cloud(sw,37.,7,.62)
 D=cloud(v('ADD',xy,v('SCALE',C.outputs['Color'],.019)),143.,6,.678)
 E=cloud(xy,635.,5,.683)
 a,b,c,d,e=[grad(n.outputs[0],8.,-4.) for n in (A,B,C,D,E)]
 x,y,_=g.n('SeparateXYZ',{0:uv}).outputs
 line=plus(y,mul(x,-.644),-.213,mul(a,.119),mul(b,.071),mul(c,.023),mul(d,.004))
 shape=plus(mul(a,.47),mul(b,.68),mul(c,.31),mul(d,.149),mul(e,.104))
 # Backlit ripples: a bright inner edge nested against a very dark ridge.
 band=bell(mul(line,3.51))
 hollow=bell(mul(plus(line,.034),11.65))
 border=bell(mul(plus(line,-.06),17.4))
 thin=bell(mul(plus(line,-.039,mul(shape,.017)),46.7))
 high=f('EXPONENT',f('MINIMUM',mul(shape,1.58),2.4))
 extinction=mul(hollow,grad(c,.19,.78))
 shell=f('MAXIMUM',.075,grad(extinction,-1.14,1.))
 blue=plus(mul(pool(.902,.786,.187,.27),1.08),mul(pool(.084,.276,.143,.282),.86),mul(pool(.05,.691,.163,.214),.28))
 amber=plus(mul(pool(.788,.665,.161,.205),.82),mul(pool(.176,.395,.158,.179),.86))
 luma=plus(mul(band,shell,.48),mul(border,.46),mul(thin,.39),.037)
 cold=mul(blue,luma,high)
 copper=mul(amber,plus(mul(hollow,.157),mul(border,.36),mul(thin,.51)),f('EXPONENT',f('MINIMUM',plus(mul(shape,1.06),mul(d,.24)),2.32)))
 # Scattered skylight with small optical depth variations at 1:1.
 back=v('SCALE',back,grad(extinction,-.57,1.01))
 cyan=v('SCALE',(.013,.06,.106),cold)
 amberglow=v('SCALE',(.185,.064,.023),copper)
 light=v('SCALE',(.049,.14,.184),mul(f('POWER',cold,1.58),.123))
  # Dense stellar associations suspended in the ionised front.
 eyelets=g.n('TexVoronoi',{0:xy,'Scale':148.},voronoi_dimensions='2D')
 seed=g.n('SeparateColor',{0:eyelets.outputs['Color']}).outputs[0]
 peak=mul(f('POWER',seed,12),f('EXPONENT',mul(-188.,eyelets.outputs[0],eyelets.outputs[0])))
 hot=v('SCALE',(1.61,2.24,3.2),mul(peak,band,blue))
 glint=mul(plus(thin,mul(.36,border)),f('POWER',high,1.43),pool(.843,.68,.64,.238))
 inner=v('SCALE',(.0145,.0029,.0007),glint)
 return v('ADD',v('ADD',v('ADD',back,cyan),hot),v('ADD',light,v('ADD',amberglow,inner)))
