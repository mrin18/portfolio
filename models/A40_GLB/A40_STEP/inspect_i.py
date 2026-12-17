import cadquery as cq, csv,sys,os,math,collections,itertools,re
from pathlib import Path
from multiprocessing import get_context
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.TopTools import TopTools_ListOfShape
os.chdir(Path(__file__).resolve().parent)
rows=list(csv.DictReader(open('Placements.csv')))
bom={r['Part file']:int(r['Quantity']) for r in csv.DictReader(open('BOM.csv'))}
assert collections.Counter(r['Master'] for r in rows)==bom
assert set(bom)==set(p.name for p in Path('Parts').glob('*.step'))
text=Path('A40_assembly.step').read_text()
assert text.count('MANIFOLD_SOLID_BREP(')==len(bom)
assert text.count('NEXT_ASSEMBLY_USAGE_OCCURRENCE')==len(rows)+10
del text
print('Importing',len(bom),len(rows),flush=True)
solids=cq.importers.importStep('A40_assembly.step').val().Solids()
assert len(solids)==len(rows)
names=[r['Original instance'] for r in rows]
items=dict(zip([int(n[:3]) for n in names],solids))
bounds=[s.BoundingBox() for s in solids]
def common(pair):
 i,j=pair
 try:
  a,b=TopTools_ListOfShape(),TopTools_ListOfShape()
  a.Append(solids[i].wrapped);b.Append(solids[j].wrapped)
  op=BRepAlgoAPI_Common()
  op.SetArguments(a);op.SetTools(b);op.SetRunParallel(False);op.SetNonDestructive(True);op.Build()
  if not op.IsDone():return i,j,-1
  return i,j,sum(abs(x.Volume()) for x in cq.Shape.cast(op.Shape()).Solids())
 except Exception as err:
  print(err,flush=True);return i,j,-1
pairs=[]
for i,j in itertools.combinations(range(len(rows)),2):
 a,b=bounds[i],bounds[j]
 if all(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))>1.e-6 for k in 'xyz'):pairs.append((i,j))
print('Bounds candidates',len(pairs),flush=True)
def valid(i):
 return i,solids[i].isValid()
with get_context('fork').Pool(5) as pool:
 with open('Interference.csv','w') as f:
  w=csv.writer(f);w.writerow(['First','Second','Common solid volume mm3','Screen'])
  for no,(i,j,v) in enumerate(pool.imap_unordered(common,pairs),1):
   result='check' if v<0 or v>1e-8 else 'clear'
   w.writerow([names[i],names[j],v,result])
   if result=='check':print('CHECK',names[i],names[j],v,flush=True)
   if not no%100:print(no,flush=True);f.flush()
 print('Validity',flush=True)
 bad=[names[i] for i,ok in pool.map(valid,range(len(rows))) if not ok]
 print('Invalid',bad,flush=True)
with open('Extents.csv','w') as f:
 w=csv.writer(f);w.writerow(['Component','xmin','ymin','zmin','xmax','ymax','zmax'])
 for n,b in zip(names,bounds):w.writerow([n,*[round(getattr(b,k),6) for k in ['xmin','ymin','zmin','xmax','ymax','zmax']]])
print('done',flush=True)
