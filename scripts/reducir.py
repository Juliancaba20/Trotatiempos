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
for o,r,c,t in [('departamentos',U+'departamento.geojson',['nam','in1'],.006),('rutas',U+'vial_nacional.geojson',['rtn'],.004),('localidades',U+'localidades.geojson',['nombre','provincia'],0),('barrios','/tmp/b.json',['BARRIO'],.0001)]:
    json.dump(capa(r,c,t),open(f'datos/{o}.geojson','w'),ensure_ascii=False,separators=(',',':'))
