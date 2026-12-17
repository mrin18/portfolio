import cadquery as cq, math, csv, os
from pathlib import Path
from functools import lru_cache
os.chdir(Path(__file__).resolve().parent)
data={int(r['Original instance'][:3]):r for r in csv.DictReader(open('Placements.csv'))}
@lru_cache(None)
def part(i):
 r=data[i]
 assert not float(r['Rotation Y deg']) and not float(r['Rotation Z deg'])
 return cq.importers.importStep('Parts/'+r['Master']).val().translate(tuple(float(r[v+' mm']) for v in 'XYZ'))
with open('Clearances.csv','w') as f:
 writer=csv.writer(f);writer.writerow(['Check','Component A','Component B','Nominal separation mm','Scope'])
 def add(n,i,j,d,scope):
  assert d>1e-6,(n,i,j,d)
  writer.writerow([n,data[i]['Original instance'],data[j]['Original instance'],round(d,7),scope])
 for i,j in [(274,268),(272,268),(268,270),(270,285)]:
  add('Axial separation',i,j,part(j).BoundingBox().zmin-part(i).BoundingBox().zmax,'All hand angles, rigid parts at nominal axial positions')
 # Dial features are bounded at Z .50 inside the small seconds sweep and .56 overall.
 dial=part(132)
 zone=dial.intersect(cq.Solid.makeCylinder(3.75,2,(0,-8.25,-1)))
 assert abs(zone.BoundingBox().zmax-.50)<.00001
 for i in [272,268,270]:
  s=part(i)
  if i==272:
   assert max(math.hypot(v.X,v.Y+8.25) for v in s.Vertices())<3.75
  add('Dial relief',132,i,s.BoundingBox().zmin-(zone if i==272 else dial).BoundingBox().zmax,'Swept vertical gap, hands only')
 for a,b in [(301,1),(303,2),(41,3),(41,4),(42,5),(42,6),(43,7),(43,8),(44,9),(44,10),(45,11),(45,12),(46,13),(46,14),(72,70),(75,74),(77,79),(84,83),(116,108),(119,117),(126,128),(127,129),(76,4),(76,41),(83,74),(290,292),(120,121),(120,292),(302,90)]:
  add('Minimum distance',a,b,part(a).distance(part(b)),'Assembled pose only. This is the closest surface distance, not necessarily axial travel.')
print('Clearance checks complete')
