# Reduce las capas descargadas (IGN, Georef, barrios) a archivos livianos en datos/
import json,sys
from shapely.geometry import shape,mapping
U='/mnt/user-data/uploads/'
def capa(ruta,campos,tol):
    out=[]
    for f in json.load(open(ruta))['features']:
        g=f['geometry']
        if g['type']!='Point': g=mapping(shape(g).simplify(tol,preserve_topology=True))
        out.append({'type':'Feature','properties':{k:f['properties'][k] for k in campos},'geometry':g})
    return {'type':'FeatureCollection','features':out}
for o,r,c,t in [('rutas',U+'vial_nacional.geojson',['rtn'],.004),('localidades',U+'localidades.geojson',['nombre','provincia'],0),('barrios',U+'barrios_geojson.txt',['nombre'],.0001),('cerros',U+'puntos_de_geomorfologia_NA100.geojson',['fna','nam','gna','alt'],0),('areas',U+'area_protegida.geojson',['gna','nam'],.004)]:
    json.dump(capa(r,c,t),open(f'datos/{o}.geojson','w'),ensure_ascii=False,separators=(',',':'))

# Departamentos: simplificación topológica (los límites compartidos se reducen una sola vez).
import shapely
F=json.load(open(U+'departamento.geojson'))['features']
g=[shapely.make_valid(shape(f['geometry'])) for f in F]
print('cobertura original válida:',shapely.coverage_is_valid(g))
# La fuente trae huecos y solapes: se reconstruye la red de límites y cada cara se asigna a un solo departamento.
g=[shapely.make_valid(shapely.set_precision(x,1e-5)) for x in g]
red=shapely.union_all(shapely.boundary(g),grid_size=1e-5)
caras=list(shapely.get_parts(shapely.polygonize(shapely.get_parts(red))))
arbol=shapely.STRtree(g); partes=[[] for _ in g]; sueltas=[]
for c in caras:
    i=arbol.query(c.representative_point(),predicate='intersects')
    if len(i): partes[i[0]].append(c)
    elif c.area<2e-3: sueltas.append(c)
duenio=[(c,n) for n,p in enumerate(partes) for c in p]; t=shapely.STRtree([c for c,_ in duenio])
for c in sueltas:
    v=[duenio[j] for j in t.query(c,predicate='intersects')]
    if v: partes[max(v,key=lambda x:c.boundary.intersection(x[0].boundary).length)[1]].append(c)
g=[shapely.coverage_union_all(p) for p in partes]
assert shapely.coverage_is_valid(g),'la cobertura sigue siendo inválida'
s=shapely.coverage_simplify(g,.004)
json.dump({'type':'FeatureCollection','features':[{'type':'Feature','properties':{k:f['properties'][k] for k in ('nam','in1')},'geometry':mapping(x)} for f,x in zip(F,s)]},open('datos/departamentos.geojson','w'),ensure_ascii=False,separators=(',',':'))
