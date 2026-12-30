import json,shapely,sys
from shapely.geometry import shape
mal=[]
import glob
for n in ['provincias']+[p[7:-5] for p in glob.glob('public/dep*.json')]:
    g=[shape(f['geometry']) for f in json.load(open(f'public/{n}.json'))['features']]
    u=shapely.union_all([shapely.make_valid(x) for x in g]); sol=sum(x.area for x in g)-u.area
    if any(not x.is_valid for x in g) or sol>1e-3: mal.append((n,sum(not x.is_valid for x in g),round(sol,5)))
h=[r for p in getattr(shapely.union_all([shape(f['geometry']) for f in json.load(open('public/provincias.json'))['features']]),'geoms') for r in p.interiors]
grietas=[r for r in h if shapely.Polygon(r).area<1e-4]
print('problemas:',mal,'grietas entre provincias:',len(grietas)); sys.exit(bool(mal) or len(grietas)>5)
