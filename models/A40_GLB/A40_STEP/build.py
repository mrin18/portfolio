import os,sys,math,csv
from math import *
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union as union
from shapely.affinity import rotate,translate,scale
masters={};records=[]
os.chdir(os.path.dirname(os.path.abspath(__file__)))
build='--step' in sys.argv
if build:
 import cadquery as cq
 ass=cq.Assembly(name='A40')
 os.makedirs('Parts',exist_ok=True)
O=(0,0);B=(-6.6,0);T=(2.8,-4.25);F=(0,-8.25);E=(4.93,-8.55);P=(7.3,-6.35);L=(10.94,-3.5);M=(3.6,0);I=(7.2,0);R=(-6.6,4.8);A=(-.4,5.4)
gold='d6a352';steel='adbcca';blue='203b59';dark='405264';ruby='bf204c';white='f6ebd0';red='ff764c';brass='be8945'
def pt(p,r,a):return p[0]+r*cos(a),p[1]+r*sin(a)
def disk(p,r):return Point(p).buffer(r,32)
def ring(p,r,h=0):return disk(p,r)-disk(p,h) if h else disk(p,r)
def line(ps,w):return LineString(ps).buffer(w/2,8)
def polar(p,r,s,w,a):return rotate(box(p[0]+r,p[1]-w/2,p[0]+s,p[1]+w/2),a,p,use_radians=True)
def arc(p,r,s,a,b,n=48):return Polygon([pt(p,r+(s-r)*j,a+(b-a)*i/n) for j in [0,1] for i in (range(n+1) if not j else reversed(range(n+1)))])
parts=[];pairs=[];circs={}
def wire(coords,z):
 pts=list(coords.coords)[:-1]
 if len(pts)==128:
  x,y=pts[0];u,v=pts[64];p=((x+u)/2,(y+v)/2);r=dist(p,pts[0])
  if max(abs(dist(p,t)-r) for t in pts)<1e-7:return cq.Wire.makeCircle(r,(*p,z),(0,0,1))
 return cq.Wire.makePolygon([(x,y,z) for x,y in pts],close=True)
def extr(g,d,h):
 return cq.Solid.extrudeLinear(wire(g.exterior,-d),[wire(w,-d) for w in g.interiors],(0,0,-h))
# Retain Revision E feature IDs to make the consolidation auditable.
families=[((j,j+1),'bridge_screw',blue) for j in (16,19,22,25,28)]
families.extend([((32,34,35),'barrel_drum_96T',brass),((37,38),'stepped_barrel_arbor',steel),
 ((122,123),'clutch_collar',steel),((281,282),'stepped_bezel',steel),
 ((286,287),'caseback_frame',dark)])
by_feature={k:entry for entry in families for k in entry[0]}
pending={}
def join_features(specs):
 solids=[fn() if fn else extr(profile,start,depth) for profile,start,depth,fn in specs]
 result=solids[0].fuse(*solids[1:]).clean()
 assert len(result.Solids())==1 and result.isValid()
 assert abs(result.Volume()-sum(q.Volume() for q in solids))<1e-7
 return result.Solids()[0]
# Feature depths increase toward the back. All diameters are nominal.
case_axes=[pt(O,18.88,pi/4+i*pi/2) for i in range(4)]
dial_axes=[(0,16.16),(0,-16.16)]
weight_axes=[pt(L,3.36,i*tau/6) for i in range(6)]
rivet_axes=[pt(O,13,a) for a in [.23,pi-.23,pi/2]]
selector_axes=[(10.6,2.3),(13,2.38)]
study=(13.84,-3.5)
def peg(p,r,a,b):
 return cq.Solid.makeCylinder(r,b-a,(*p,-b))
def crown_drive(x,length):
 return axial(disk(O,.226).intersection(box(-.3,-.175,.3,.175)),x,length)
def detail(n,s,p):
 def add(*objs):
  nonlocal s
  s=s.fuse(*objs).clean()
 def remove(*objs):
  nonlocal s
  s=s.cut(*objs).clean()
 if n==30:
  # Lands under selector levers support both edges of their endshake.
  for q in selector_axes:add(peg(q,.325,.98,1.55).cut(peg(q,.22,.96,1.58)))
 if n==31:
  add(extr(line([(11.8,-3.5),study],.76),5.2,.55))
  remove(peg(study,.105,5.18,5.8))
  add(peg(L,.45,5.11,5.2).cut(peg(L,.39,5.09,5.22)))
 if n in (55,56):add(peg(p,.095,2.88,3.05))
 if n==54:remove(*[peg(q,.095,2.86,3.12) for q in tips])
 if n==57:
  q=pt(L,.98,u+pi)
  add(peg(q,.18,3.12,3.28));remove(peg(q,.07,3.11,3.29))
 if n==58:add(peg(p,.07,3.12,3.26))
 if n==59:remove(*[peg(q,.08,3.59,4.03) for q in weight_axes])
 if 60<=n<=65:add(peg(p,.08,3.70,4.02))
 if n==68:add(peg(p,.105,4.92,5.69))
 if n==69:
  add(peg(study,.225,4.92,5.11));remove(peg(study,.105,4.9,5.12))
 # End plugs and keyed spring seats
 if n in [72,82,114,118]:
  a,b={72:(7.08,7.28),82:(7.02,7.20),114:(.11,.31),118:(.13,.33)}[n]
  remove(peg(p,.1,a,b))
 if n in [75,84,116,119]:
  a,b={75:(7.10,7.27),84:(7.04,7.19),116:(.12,.29),119:(.14,.31)}[n]
  add(peg(p,.1,a,b))
 if n==76:remove(peg(O,.23,7.93,8.51))
 if n==99:remove(peg(O,.25,8.48,8.65))
 if n==100:
  s=peg(O,.49,8.62,8.84).cut(cq.Solid.makeBox(1.2,.12,.13,(-.6,-.06,-8.85)))
  add(peg(O,.23,7.98,8.62))

 if n==81:remove(peg(pt(A,.3,pi/2),.12,6.67,6.89))
 if n==82:add(peg(p,.12,6.70,6.88))
 if n in [85,86,130,131]:
  q=(-12.6,4.4) if n<100 else (8.2,5.59)
  a,b=(6.86,7.07) if n<100 else (.57,.85)
  key=lambda start,end:extr(disk(q,.14).intersection(box(q[0]-.2,q[1]-.2,q[0]+.09,q[1]+.2)),start,end-start)
  if n in (85,130):
   add(peg(q,.23,a,b));remove(key(a-.01,b+.01))
  else:add(key(a,b))
 if n in (101,102):
  remove(*[peg(q,.19,7.52,8.62) for q in rivet_axes])
  if n==101:remove(*[peg(q,.30,7.52,7.65) for q in rivet_axes])
 if 103<=n<=105:
  add(peg(p,.19,7.65,8.6));add(peg(p,.29,7.55,7.65))
 if n in (126,127):add(peg(p,.34,.27,.52))
 if n==132:add(*[peg(q,.23,0,.62) for q in dial_axes])
 if n==278:remove(*[peg(q,.23,-.01,.72) for q in dial_axes])
 if n==277:
  remove(*[peg(q,.30,-.46,1.51) for q in case_axes],*[peg(q,.30,6.91,8.9) for q in case_axes])
 if n in [281,286]:
  a,b,lo,hi=(-2.43,-.43,-2.43,-2.11) if n==281 else (8.88,10.15,9.83,10.15)
  remove(*[peg(q,.33,a,b) for q in case_axes],*[peg(q,.55,lo,hi) for q in case_axes])
 # Wheel end stops and seats. Leave 0.03 mm axial travel to each bearing.
 if 41<=n<=46:
  rad=piv[n-40][1]
  remove(peg(p,rad+.03,5.17,5.82).cut(peg(p,rad-.05,5.15,5.84)))
  if n in [41,43]:
   add(peg(p,rad+.07,2.13,2.25))
   if n==41:remove(peg(p,.15,-1.36,-1.22))
   else:remove(peg(p,.09,-.66,-.54))
  else:
   remove(peg(p,rad+.03,1.54,2.13).cut(peg(p,rad-.05,1.53,2.15)))
 if n==273:add(peg(O,.15,-1.35,-1.24))
 if n==274:add(peg(F,.09,-.65,-.56))


 if n in (37,39,40,66,67,68):
  def tang(origin,r1,r2,w,a,b):
   return extr(polar(origin,r1,r2,w,0),a,b-a)
  if n==37:remove(tang(B,.82,1.035,.09,2.59,4.05))
  if n==39:
   add(tang(B,.82,1.02,.09,2.68,3.96))
   add(tang(B,4.755,4.89,.084,2.68,3.96))
  if n==40:remove(tang(B,4.755,4.89,.084,2.67,3.97))
  if n==66:remove(tang(L,.34,.421,.015,4.17,4.81))
  if n==68:remove(tang(L,2.72,2.82,.015,4.33,4.70))
  if n==67:
   add(tang(L,.34,.42,.015,4.44,4.63))
   add(tang(L,2.734,2.82,.015,4.44,4.63))
 if n==31:add(peg(A,.46,5.75,6.26).cut(peg(A,.245,5.74,6.27)))
 if n==77:
  remove(peg(A,.49,6.65,6.69))
  add(peg(A,.39,6.55,6.65))
 if n==79:remove(peg(A,.415,6.52,6.69))
 if n==81:add(peg(A,.65,6.61,6.68).cut(peg(A,.49,6.60,6.69)))
 if n==79:remove(peg(A,.65,6.61,6.69))
 if n==83:
  # Remove the tiny local overlap at the upper pawl tip.
  remove(peg(R,1.957,6.88,7.11))

 if n==110:remove(peg(O,.32,1.01,1.16))
 if n==111:
  add(peg(O,.32,1.01,1.15).cut(peg(O,.29,1.,1.16)))
  add(peg(O,.38,1.41,1.49).cut(peg(O,.29,1.40,1.50)))
 if n==112:remove(peg(O,.544,.15,.3))
 if n==113:add(peg(O,.544,.15,.29).cut(peg(O,.486,.14,.30)))
 if n==119:add(peg(I,.34,.14,1.11).cut(peg(I,.217,.13,1.12)))
 if n==116:add(peg(M,.35,.12,.25).cut(peg(M,.215,.11,.26)))
 if n in (114,118):add(peg(p,.32,1.45,1.55))
 if n==72:add(peg(R,.34,5.75,5.79))
 if n==75:add(peg(R,.37,7.14,7.27).cut(peg(R,.224,7.13,7.28)))
 if n==84:add(peg(U,.39,7.12,7.19).cut(peg(U,.26,7.11,7.20)))
 if n==115:
  add(peg(M,.29,.43,.53).cut(peg(M,.215,.42,.54)))
  add(peg(M,.29,1.15,1.25).cut(peg(M,.215,1.14,1.26)))
 if n==107:remove(peg(M,.29,1.14,1.25))
 if n==108:remove(peg(M,.29,.43,.54))
 if n==73:
  for a,b in [(6.0,6.1),(6.81,6.91)]:add(peg(R,.29,a,b).cut(peg(R,.225,a-.01,b+.01)))
 if n==70:remove(peg(R,.29,6.,6.11))
 if n==74:remove(peg(R,.29,6.8,6.91))
 if n==78:remove(peg(O,.81,6.56,6.69))
 if n==80:add(peg(O,.81,6.56,6.68).cut(peg(O,.55,6.55,6.69)))
 if n==89:add(peg(O,1.66,7.42,7.46).cut(peg(O,1.49,7.41,7.47)))
 if n==87:remove(peg(O,1.66,7.42,7.47).cut(peg(O,1.49,7.41,7.48)))
 if n==281:remove(peg(O,17.96,-2.44,-2.32).cut(peg(O,17.62,-2.45,-2.31)))
 if n==283:add(peg(O,17.96,-2.42,-2.32).cut(peg(O,17.62,-2.43,-2.31)))
 return s
def case_fastener(q,front):
 # Nominal thread envelope only. Slots stop within the head.
 a,b=(-2.11,1.39) if front else (7.03,9.83)
 start=-2.39 if front else 9.83
 head=peg(q,.52,start,start+.28)
 tool=cq.Solid.makeBox(1.4,.16,.16,(q[0]-.7,q[1]-.08,2.25 if front else -10.13))
 return head.cut(tool).fuse(peg(q,.30,a,b)).clean()
def put(name,g,d,h,c=steel,custom=None):
 g=g.simplify(.00005)
 assert g.is_valid and g.geom_type=='Polygon',(name,g.geom_type)
 idx=len(parts)+1
 if idx>=138:idx+=139
 elif idx>=135:idx+=137
 elif idx==134:idx+=136
 elif idx>=133:idx+=135
 id='%03d_'%idx+name
 parts.append((id,group,g,d,d+h,c,custom))
 if build:
  merged=idx in by_feature
  if merged:
   ids,name,c=by_feature[idx]
   pending[idx]=(g,d,h,custom)
   if idx!=ids[-1]:return
   specs=[pending[i] for i in ids]
   id='%03d_'%ids[0]+name
   g=specs[0][0]
   d=min(t[1] for t in specs)
   h=max(t[1]+t[2] for t in specs)-d
   custom=lambda:join_features(specs)
  key=('merged',name) if merged else (round(g.area,7),round(h,7),c)
  x,y=g.centroid.coords[0]
  z=-d-h/2
  x,y,z=[round(t,10) for t in (x,y,z)]
  if name=='integral_dial':x=y=z=0.
  if name=='rotor_bolt':x=y=0.
  if name=='clutch_collar':x=9.19
  combined=name in ('hour_hand','minute_hand')
  if combined:x=y=0.;z=round(-d-h,10)
  ang=0.
  if name in ('minute_tick','hour_index','second_tick','luminous_inlay'):
   ang=round(degrees(atan2(y-(F[1] if name=='second_tick' else 0),x)),6)
  flip=name=='summit' and x>0
  local=translate(g,-x,-y)
  if flip:local=scale(local,xfact=-1,origin=(0,0))
  local=rotate(local,-ang,origin=(0,0))
  if key not in masters:
   print(id,flush=True)
   s=custom() if custom else extr(g,d,h)
   s=detail(int(id[:3]),s,(x,y))
   assert s.isValid() and len(s.Solids())==1,id
   s=s.translate((-x,-y,-z))
   if ang:s=s.rotate((0,0,0),(0,0,1),-ang)
   if flip:s=s.rotate((0,0,0),(0,1,0),180)
   if name!='integral_dial' and not combined and name not in ('stepped_bezel','caseback_frame','integral_crown'):cq.exporters.export(s,'Parts/'+id+'.step')
   masters[key]=(id,s,local,cq.Color(*[int(c[i:i+2],16)/255 for i in (0,2,4)],.2 if 'crystal' in name else 1))
  base,s,ref,color=masters[key]
  if id!=base:
   assert ref.symmetric_difference(local).area<1e-7,(base,id)
   assert not custom or name in ('rotor_ball','bridge_screw','selector_pivot','front_screw','rear_screw')
  loc=cq.Location((x,y,z),(0,180 if flip else 0,ang))
  groups[-1].add(s,loc=loc,name=id,color=color)
  if name=='integral_dial':
   dial=groups[-1].children[-1]
   for face in s.Faces():
    b=face.BoundingBox()
    h=round(b.zmax,4)
    shade={.46:gold,.47:dark if face.Area()>1 or face.geomType()=='CYLINDER' else white,.48:gold,.5:white,.52:gold,.53:gold,.56:white}.get(h,blue)
    dial.addSubshape(face,color=cq.Color(*[int(shade[i:i+2],16)/255 for i in (0,2,4)]))
   dial.export('Parts/'+id+'.step')
  if combined:
   child=groups[-1].children[-1]
   for face in s.Faces():
    shade=white if face.BoundingBox().zmax>h-.018 else gold
    child.addSubshape(face,color=cq.Color(*[int(shade[i:i+2],16)/255 for i in (0,2,4)]))
   standalone=child._copy()
   standalone.loc=cq.Location()
   standalone.export('Parts/'+id+'.step')
  if name in ('stepped_bezel','caseback_frame','integral_crown'):
   node=groups[-1].children[-1]
   for f in s.Faces():
    mid=f.Center().z+z
    if name=='integral_crown':
     bb=f.BoundingBox()
     lo,hi=round(x+bb.xmin,6),round(x+bb.xmax,6)
     if lo>=23.19 and hi>23.19:shade=blue
     elif lo>=22.93 and hi>22.93:shade=gold
     elif hi<=20.77 and lo<20.77:shade=gold
     else:shade=steel
    elif name=='stepped_bezel':shade=dark if mid<1.66001 else steel
    else:shade=steel if mid>=-9.19001 else dark
    node.addSubshape(f,color=cq.Color(*[int(shade[i:i+2],16)/255 for i in (0,2,4)]))
   alone=node._copy()
   alone.loc=cq.Location()
   alone.export('Parts/'+id+'.step')
  records.append([id,group,base+'.step',x,y,z,180 if flip else 0,ang,c])
def section(n):
 global group,a
 group=n
 if build:
  a=cq.Assembly(name=n)
  # add groups at completion
  groups.append(a)
groups=[]
def cyl(n,p,r,b,d,end,c=steel):put(n,ring(p,r,b),d,end-d,c)
def screw(n,p,d,e,r=.48):
 cyl(n+'_shank',p,r*.48,0,d,e,steel)
 put(n+'_head',disk(p,r),e,.16,blue,lambda:peg(p,r,e,e+.16).cut(cq.Solid.makeBox(1.2,.12,.1,(p[0]-.6,p[1]-.06,-e-.17))))
def wheel(p,n,m,b,ang=0,sp=0,kind=''):
 r=n*m/2
 # relieved tooth approximation
 pat=[(-.46,-1.1),(-.265,-.45),(-.221,0),(-.130,.72),(.130,.72),(.221,0),(.265,-.45),(.46,-1.1)]
 if kind:pat=[(-.46,-1),(.15,1),(.25,1),(.24,-1)]
 g=Polygon([pt(p,r+t*m,ang+tau*(i+f)/n) for i in range(n) for f,t in pat])-disk(p,b)
 if sp:
  for i in range(sp):g-=arc(p,max(b+.24,r*.25),r-max(2*m,.42),tau*i/sp+.13,tau*(i+1)/sp-.13,16)
 return g
def mesh(n,p,q,k,l,b1,b2,d,h=.25,s=5,t=0):
 m=2*dist(p,q)/(k+l);ang=atan2(q[1]-p[1],q[0]-p[0])
 pairs.append([n,*p,*q,k,l,m,dist(p,q),k/l])
 for j,(v,z,b,phi,sp) in enumerate([(p,k,b1,ang,s),(q,l,b2,ang+pi+pi/l,t)]):
  put(n+('_driving_' if not j else '_driven_')+str(z)+'T',wheel(v,z,m,b,phi,sp),d,h,gold if sp else steel)
def spiral(n,p,r,s,turn,w,d,h):
 pts=[pt(p,r+(s-r)*i/(40*turn),tau*i/40) for i in range(40*turn+1)]
 put(n,line(pts,w).simplify(.001),d,h,steel)
section('Frame')
piv=[(B,.46),(O,.29),(T,.19),(F,.17),(E,.15),(P,.14),(L,.15)]
bolts=[(-11,-5),(-10,6),(5,11),(12,3),(1,-13.5)]
plate=disk(O,15.4)
bridge=union([line([bolts[0],B,bolts[1],R,A,bolts[2]],2.4),line([B,O,T,F,bolts[4]],1.65),line([F,E,P,L,bolts[3]],1.35),line([O,A],2),line([B,R],1.8),line([(-10,6),(-12.6,4.4)],1.31)])
for p,r in piv:
 for j,d in enumerate([1.55,5.2]):
  u=r+.23
  if j:bridge-=disk(p,u)
  else:plate-=disk(p,u)
  cyl(('back_' if j else 'front_')+['barrel','centre','third','fourth','escape','fork','balance'][piv.index((p,r))]+'_bearing',p,u,r+.015 if p==B or (j==0 and p in [O,F]) else r-.035,d,d+.55,ruby)
for i,p in enumerate(bolts):
 plate-=disk(p,.2304);bridge-=disk(p,.26)
 cyl('bridge_pillar',p,.6,.26,2.1,5.2,dark)
 screw('bridge_fix',p,1.55,5.75)
# Revision H. Nominal mating dimensions only. Shoulder seats on mounting face.
front_seats=[M,I,(10.6,2.3),(13,2.38),(8.2,5.59)]
rear_seats=[R,A,(-12.6,4.4)]
for p in front_seats:
 assert plate.contains(disk(p,.26))
 plate-=disk(p,.15)
for p in rear_seats:
 assert bridge.contains(disk(p,.28))
 bridge-=disk(p,.15)
def seated(n,p,r,start,end):
 front=p in front_seats
 assert (front and end==1.55) or (p in rear_seats and start==5.75)
 def part():
  shaft=extr(disk(p,r),start,end-start)
  pilot=extr(disk(p,.15),end if front else start-.50,.50)
  return shaft.fuse(pilot).clean().Solids()[0]
 put(n,disk(p,r),start if front else start-.5,end-start+.5,steel,part)
def bridge_with_socket():
 # 0.20 deep concentric seat around the back centre bearing.
 base=extr(bridge,5.2,.55)
 return base.cut(extr(disk(O,.70),5.55,.22)).clean().Solids()[0]
def rotor_mount():
 # Bearing and centre staff remain accessible from the underside.
 foot=extr(ring(O,.70,.56),5.55,.20)
 lip=extr(disk(O,.78),5.75,.16).cut(extr(disk(O,.56),5.74,.07))
 stem=extr(disk(O,.53),5.91,2.59)
 return foot.fuse(lip,stem).clean().Solids()[0]
put('mainplate',plate,1.55,.55,dark)
put('open_train_bridge',bridge,5.2,.55,steel,bridge_with_socket)
section('Barrel')
mesh('drum_centre',B,O,96,12,5.25,.29,2.38,.34,0)
cyl('barrel_wall',B,5.25,4.96,2.38,4.28,brass)
cyl('drum_floor',B,4.96,.49,2.38,2.54,gold)
cyl('drum_cover',B,4.96,.49,4.1,4.28,gold)
cyl('winding_arbor',B,.46,0,1.55,6.15)
cyl('spring_hub',B,.95,.46,2.6,4.04)
spiral('mainspring',B,1.01,4.76,16,.116,2.68,1.28)
put('slipping_bridle',arc(B,4.82,4.95,-.1,2.6),2.68,1.28,blue)
section('Going_train')
for (p,r),n,start in zip(piv[1:],['centre','third','seconds','escape','pallet','balance'],[-1.35,1.55,-.65,1.55,1.55,1.55]):cyl(n+'_staff',p,r,0,start,5.75)
mesh('centre_third',O,T,80,10,.29,.19,4.54)
mesh('third_fourth',T,F,90,12,.19,.17,3.87)
mesh('fourth_escape',F,E,96,8,.17,.15,3.26)
section('Regulation')
put('escape_15T',wheel(E,15,.256,.15,.12,5,'escape'),2.58,.24,gold)
u=atan2(L[1]-P[1],L[0]-P[0])
tips=[pt(E,2.39,u+v) for v in [-.85,.36]]
fork=union([disk(P,.38),line([tips[0],P,tips[1]],.24),line([P,pt(P,1.87,u)],.32)]+[line([pt(P,1.72,u),pt(P,3.95,u+v)],.19) for v in [-.093,.093]])-disk(P,.14)
put('lever_fork',fork,2.88,.2,blue)
for p in tips:cyl('pallet_stone',p,.18,0,2.54,2.88,ruby)
cyl('roller_table',L,1.02,.15,3.12,3.28,gold)
cyl('impulse_jewel',pt(L,.98,u+pi),.115,0,2.86,3.12,ruby)
bal=ring(L,3.55,3.19).union(disk(L,.47))
for i in range(3):bal=bal.union(polar(L,.25,3.36,.3,i*tau/3))
put('balance_rim',bal-disk(L,.15),3.6,.42,gold)
for i in range(6):cyl('timing_weight',pt(L,3.36,i*tau/6),.155,0,4.02,4.19,steel)
cyl('collet',L,.41,.15,4.18,4.8,brass)
spiral('hairspring',L,.4187,2.735,12,.01735,4.44,.19)
cyl('stud',pt(L,2.9,0),.156,0,4.34,4.92,blue)
put('regulator_index',union([ring(L,.56,.19),polar(L,.35,3.13,.32,0)]),4.92,.19,steel)
section('Automatic')
mesh('reduction_barrel',R,B,10,58,.225,.46,5.82,.28,0,6)
seated('pawl_post',R,.21,5.75,7.27)
cyl('winding_sleeve',R,.36,.225,6.1,6.81,gold)
put('pawl_ratchet_24T',wheel(R,24,.15,.225,0,0,'ratchet'),6.81,.29,gold)
cyl('pawl_retainer',R,.44,0,7.27,7.38,blue)
put('rotor_spindle',disk(O,.78),5.55,2.95,steel,rotor_mount)
seated('eccentric_post',A,.24,5.75,6.68)
mesh('rotor_eccentric',O,A,16,48,.55,.255,6.3,.38,0,5)
cyl('rotor_tube',O,.96,.55,6.68,7.46,dark)
U=pt(A,.3,pi/2)
cyl('cam_shoulder',A,.82,0,6.68,6.88,gold)
cyl('cam_pin',U,.25,0,6.88,7.19)
pawl=ring(U,.59,.27)
for j in [1,-1]:
 end=pt(R,2.04,j*pi/2)
 pawl=pawl.union(line([pt(U,.44,j*2.2),(-2.1,4.8+2.22*j),(-5,4.8+2.2*j),end,pt(R,2.04,j*1.69)],.18))
put('double_winding_pawl',pawl,6.9,.18,steel)
cyl('pawl_cap',U,.43,0,7.19,7.31,blue)
put('click_spring',line([(-12.6,4.4),(-11.1,6.1),(-9.9,6.1),(-8.595,5.1)],.18),6.86,.21,blue)
seated('click_anchor',(-12.6,4.4),.27,5.75,6.86)
cyl('drive_flange',O,2.19,.96,7.38,7.46,brass)
cyl('rotor_inner_race',O,.79,.53,7.46,8.5,steel)
cyl('rotor_outer_race',O,1.87,1.43,7.46,8.5,steel)
for i in range(9):
 p=pt(O,1.11,i*tau/9)
 put('rotor_ball',disk(p,.315),7.665,.63,steel,lambda:cq.Solid.makeSphere(.315,(*p,-7.98),angleDegrees1=-90))
cyl('rotor_cover',O,1.38,.25,8.5,8.62,gold)
put('rotor_bolt',disk(O,.5)-box(-.6,-.08,.28,.08),8.5,.27,blue)
rot=union([ring(O,2.62,1.87),arc(O,10.9,14.95,.12,pi-.12,96)]+[polar(O,2,11.6,w,a) for a,w in [(.245,1.42),(pi-.245,1.42),(pi/2,2.42)]])
put('oscillating_weight_carrier',rot,7.53,.48,gold)
put('heavy_alloy_segment',arc(O,11.24,14.86,.14,pi-.14,96),8.01,.59,dark)
for a in [.23,pi-.23,pi/2]:
 cyl('weight_rivet',pt(O,13,a),.43,0,8.6,8.74,gold)
section('Motion_works')
mesh('cannon_minute',O,M,12,36,.32,.215,1.15,.26,0,4)
mesh('minute_hour',M,O,10,40,.215,.544,.29,.24,0,4)
cyl('cannon_friction_tube',O,.459,.29,-1.2,1.15,brass)
cyl('cannon_liner',O,.32,.29,1.15,1.41,brass)
cyl('hour_pipe',O,.695,.486,-.93,.29,gold)
cyl('hour_bush',O,.544,.486,.29,.53,steel)
seated('minute_post',M,.2,.12,1.55)
cyl('minute_tube',M,.394,.215,.53,1.15,brass)
cyl('minute_keeper',M,.39,0,.04,.12,steel)
# 36T minute wheel has its space on the right, so idler presents a tooth
idler_profile=wheel(I,12,.15,.22,pi)
def integral_idler():
 body=extr(idler_profile,1.15,.26)
 pins=[cq.Solid.makeCylinder(.022,.1,(*pt(I,.594,i*tau/18),-1.15)) for i in range(18)]
 single=body.fuse(*pins).clean()
 assert len(single.Solids())==1 and single.isValid()
 assert abs(single.Volume()-body.Volume()-18*pi*.022**2*.1)<1e-9
 return single.Solids()[0]
put('setting_idler_12T_integral',idler_profile,1.15,.26,steel,integral_idler)
seated('idler_post',I,.205,.14,1.55)
cyl('idler_keeper',I,.34,0,.04,.14)
section('Keyless')
def axial(g,x,h,z=.76):
 return extr(g,0,h).rotate((0,0,0),(0,1,0),-90).translate((x,0,-z))
def shaft(n,r,b,x,end,c=steel,z=.76):
 g=ring(O,r,b)
 put(n,box(x,-r,end,r),z-r,2*r,c,lambda:axial(g,x,end-x,z))
def stem():
 return crown_drive(7.777,1.963).fuse(axial(disk(O,.226),9.74,10.55),crown_drive(20.29,1.56)).clean()
put('setting_stem',box(7.777,-.226,21.85,.226),.534,.452,steel,stem)
put('sliding_pinion_10T',box(7.784,-.378,8.8,.378),.382,.756,steel,lambda:axial(wheel(O,10,.066,0,pi/10)-disk(O,.23).intersection(box(-.3,-.178,.3,.178)),7.784,1.016))
shaft('clutch_neck',.31,.23,8.8,9.34)
shaft('clutch_flange',.54,.23,9.34,9.58)
shaft('stem_collar',.42,.226,11.8,12.42)
shaft('stem_bushing',.57,.25,13.9,16.98,dark)
for p in [(10.6,2.3),(13,2.38)]:seated('selector_pivot',p,.205,.27,1.55)
put('setting_yoke',union([line([(9.04,.49),(9.04,1.46),(10.6,2.3),(10.6,3.6)],.31),disk((10.6,2.3),.47)])-disk((10.6,2.3),.22),.56,.38,gold)
put('pull_lever',union([line([(11.59,.45),(13,2.38),(10.94,3.54)],.31),disk((13,2.38),.47)])-disk((13,2.38),.22),.56,.38,steel)
put('detent_leaf',line([(8.2,5.59),(9.44,4.22),(10.17,4.02),(10.6,3.92),(11.12,4.09),(11.52,3.9)],.19),.57,.28,blue)
seated('leaf_anchor',(8.2,5.59),.24,.85,1.55)
section('Display')
blank=disk(O,16.83)-disk(O,.78)-disk(F,.29)
def integral_dial():
 base=extr(blank,-.42,.42)
 features=[extr(ring(O,15.97,15.91),-.46,.04),extr(ring(F,3.96,.31),-.47,.05),extr(ring(F,4.1,4.03),-.48,.06)]
 for i in range(60):
  a=pi/2-i*tau/60
  if i%5:features.append(extr(polar(O,15,15.62,.095,a),-.47,.05))
  else:
   features.append(extr(polar(O,12.85,15.61,1.14 if not i else .67,a),-.53,.11))
   features.append(extr(polar(O,13.09,15.38,.73 if not i else .35,a),-.56,.03))
  features.append(extr(polar(F,3.16 if i%5==0 else 3.57,3.84,.1 if i%5==0 else .058,i*tau/60),-.5,.03))
 for j in [-1,1]:
  features.append(extr(Polygon([(j*.12,6.45),(j*1.72,6.45),(j*.12,8.37)]),-.52,.1))
 unified=base.fuse(*features)
 assert len(features)==137 and len(unified.Solids())==1 and unified.isValid()
 assert abs(unified.Volume()-base.Volume()-sum(q.Volume() for q in features))<1e-6
 return unified.Solids()[0]
put('integral_dial',blank,-.56,.56,blue,integral_dial)
def hand(n,p,r,b,w,l,deg,d,h,c):
 shape=union([disk(O,r),Polygon([(0,w/2),(l*.83,w*.34),(l,0),(l*.83,-w*.34),(0,-w/2)])])-disk(O,b)
 body=translate(rotate(shape,90-deg,origin=O),*p).simplify(.00005)
 if p!=O:
  put(n,body,d,h,c)
  return
 strip=polar(p,r+.3,l*.82,w*.45,radians(90-deg))
 def integrated():
  base=extr(body,d,h)
  relief=extr(strip,d-.036,.036)
  result=base.fuse(relief)
  assert len(result.Solids())==1 and result.isValid()
  assert abs(result.Volume()-base.Volume()-relief.Volume())<1e-8
  return result.Solids()[0]
 put(n,body,d-.036,h+.036,c,integrated)
hand('hour_hand',O,1.08,.695,1.23,10.19,304.3,-.93,.18,gold)
hand('minute_hand',O,.76,.459,.83,15.31,51.6,-1.19,.15,gold)
hand('seconds_hand',F,.4,.17,.21,3.74,216,-.65,.10,red)
cyl('centre_cap',O,.45,0,-1.45,-1.35,gold)
cyl('seconds_cap',F,.22,0,-.70,-.65,gold)
section('Case')
def drill(g,d,h,r=.78):
 return extr(g,d,h).cut(axial(disk(O,r),14,9))
mid=ring(O,20,17)
def case():
 s=drill(mid,-.44,9.33,.74)
 for i in [-1,1]:
  for j in [-1,1]:
   lug=Polygon([(i*x,j*y) for x,y in [(10,16),(14.5,12.8),(13.35,22.93),(12.76,23.5),(10,23.5)]])
   s=s.fuse(extr(lug,.34,6.66))
 for j in [-1,1]:
  s=s.cut(cq.Solid.makeCylinder(.53,32,(-16,j*21.52,-3.88),(1,0,0)))
 return s.clean()
put('middle_case_and_drilled_lugs',mid,-.44,9.33,steel,case)
spacer=ring(O,17,15.44)
put('movement_ring',spacer,0,8.89,dark,lambda:drill(spacer,0,8.89,.57))
cyl('plate_support',O,15.44,14.97,2.1,2.31,dark)
cyl('dial_support',O,15.44,14.96,1.33,1.55,gold)
put('inner_bezel',ring(O,19.93,16.29),-1.66,1.22,dark,lambda:extr(ring(O,19.93,16.29),-1.66,1.22).fuse(extr(ring(O,16.78,16.29),-.44,.02)).clean())
cyl('bezel_lip',O,19.65,17.46,-2.42,-1.66,steel)
cyl('polished_trim',O,18.14,17.46,-2.54,-2.42,gold)
cyl('front_seal',O,17.46,17.24,-2.44,-1.66,dark)
cyl('front_crystal',O,17.24,0,-2.64,-1.66,'bce6f4')
cyl('back_flange',O,19.95,15.27,8.89,9.19,steel)
cyl('exhibition_back',O,19.66,16.45,9.19,10.14,dark)
cyl('back_seal',O,16.45,16.24,9.19,10.06,blue)
cyl('rear_crystal',O,16.24,0,9.19,10.09,'bce6f4')
shaft('crown_tube',.74,.36,17,20.34)
shaft('stem_gasket',.36,.23,19.31,20.28,blue)
def crown():
 # Turned shoulders and 44 straight grip flutes on one blank.
 body=axial(wheel(O,44,.115,0),20.77,2.16)
 shoulders=[axial(disk(O,r),x,h) for r,x,h in [(1.37,20.4,.37),(2.19,22.93,.26),(1.67,23.19,.09)]]
 blank=body.fuse(*shoulders).clean()
 hole=axial(disk(O,.23).intersection(box(-.3,-.178,.3,.178)),20.39,1.56)
 solid=blank.cut(hole).clean()
 assert solid.isValid() and len(solid.Solids())==1
 return solid.Solids()[0]
put('integral_crown',box(20.4,-2.6128,23.28,2.6128),.76-2.6128,5.2256,steel,crown)
for front in (True,False):
 for q in case_axes:
  put('front_screw' if front else 'rear_screw',disk(q,.52),-2.39 if front else 7.03,3.78 if front else 3.08,steel,lambda:case_fastener(q,front))
section('Retention')
cyl('barrel_front_stop',B,.55,.46,2.13,2.31,steel)
cage=ring(O,1.405,.815)
for i in range(9):cage-=disk(pt(O,1.11,i*tau/9),.261)
put('ball_separator',cage,8.18,.075,brass)
cyl('barrel_rear_stop',B,.55,.46,4.37,5.17,steel)
# Use inspect_i.py on the STEP solids. Flat profiles omit the turned shoulders.
if build:
 for a in groups:ass.add(a)
 from collections import Counter
 counts=Counter(r[2] for r in records)
 with open('Placements.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['Original instance','Group','Master','X mm','Y mm','Z mm','Rotation Y deg','Rotation Z deg','Finish HEX']);w.writerows(records)
 with open('BOM.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['Part file','Quantity','Finish HEX','First group'])
  for base,_,_,_ in masters.values():
   r=next(i for i in records if i[0]==base)
   w.writerow([r[2],counts[r[2]],r[-1],r[1]])
 print(len(masters),len(records),flush=True)
 ass.export('A40_assembly.step')
 print('Exported',flush=True)
with open('Gearing.csv','w') as f:
 w=csv.writer(f);w.writerow(['Mesh','X1','Y1','X2','Y2','Z1 teeth','Z2 teeth','module mm','pitch centres mm','speed magnitude ratio']);w.writerows(pairs)
