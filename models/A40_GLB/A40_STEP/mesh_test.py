"""Sample isolated spur pairs over one tooth pitch. Units mm and degrees."""
from build import *
with open('Mesh_samples.csv','w') as out:
 w=csv.writer(out);w.writerow(['Pair','Samples','Peak interference area mm2','Minimum separation mm','Maximum separation mm'])
 for label,x,y,u,v,k,l,m,cd,ratio in pairs+[['setting',*M,*I,36,12,.15,3.6,3]]:
  p,q=(x,y),(u,v)
  ang=atan2(v-y,u-x)
  g=wheel(p,k,m,.1,ang)
  t=wheel(q,l,m,.1,ang+pi+pi/l)
  vals=[]
  for i in range(48):
   a=rotate(g,360*i/(48*k),origin=p);b=rotate(t,-360*i/(48*l),origin=q)
   vals.append((a.intersection(b).area,a.distance(b)))
  row=[label,len(vals),max(v[0] for v in vals),min(v[1] for v in vals),max(v[1] for v in vals)]
  print(*row);w.writerow(row)
