import json,re,unicodedata,urllib.request
R='https://raw.githubusercontent.com/'; N=R+'nvkelso/natural-earth-vector/master/geojson/'
get=lambda u:json.load(urllib.request.urlopen(u))['features']
key=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s or'').encode('ascii','ignore').decode().lower())
rnd=lambda c:round(c,5) if isinstance(c,(int,float)) else [rnd(x) for x in c]
multi=lambda g:g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
feat=lambda i,g:{'type':'Feature','properties':{'id':i},'geometry':{'type':g['type'],'coordinates':rnd(g['coordinates'])}}
pt=lambda x,y:{'type':'Point','coordinates':[x,y]}
def save(n,d): json.dump({'type':'FeatureCollection','features':[feat(*x) for x in d.items()]},open(f'public/{n}.json','w'),separators=(',',':'))
J=[]
def juego(id,titulo,consigna,mapa,items,grupo='Argentina',sub=None):
    J.append(dict(id=id,titulo=titulo,grupo=grupo,sub=sub,items=[dict(id=i,nombres=n,mapa=mapa,consigna=consigna,**({'ctx':x[0]} if x else {})) for i,n,*x in items]))
CABA='Ciudad Autónoma de Buenos Aires'
P={'Buenos Aires':'La Plata',CABA:'','Catamarca':'San Fernando del Valle de Catamarca','Chaco':'Resistencia','Chubut':'Rawson','Córdoba':'Córdoba','Corrientes':'Corrientes','Entre Ríos':'Paraná','Formosa':'Formosa','Jujuy':'San Salvador de Jujuy','La Pampa':'Santa Rosa','La Rioja':'La Rioja','Mendoza':'Mendoza','Misiones':'Posadas','Neuquén':'Neuquén','Río Negro':'Viedma','Salta':'Salta','San Juan':'San Juan','San Luis':'San Luis','Santa Cruz':'Río Gallegos','Santa Fe':'Santa Fe','Santiago del Estero':'Santiago del Estero','Tierra del Fuego':'Ushuaia','Tucumán':'San Miguel de Tucumán'}
K={key(n):n for n in P}; K[key('Ciudad de Buenos Aires')]=CABA
ALIAS={CABA:['CABA','Ciudad de Buenos Aires','Capital Federal']}
CORTO={'Catamarca':'Catamarca','Jujuy':'Jujuy','Tucumán':'Tucumán'}
P5=['Chile','Bolivia','Paraguay','Brasil','Uruguay']
ISO=dict(zip(['CHL','BOL','PRY','BRA','URY','ARG'],P5+['Argentina']))
adm=get(N+'ne_10m_admin_1_states_provinces.geojson')
malv=[x for f in adm if f['properties']['adm0_a3']=='FLK' for x in multi(f['geometry'])]; assert malv
prov={K[key(f['properties']['name'])]:f['geometry'] for f in adm if f['properties']['adm0_a3']=='ARG'}; assert len(prov)==24
prov['Tierra del Fuego']={'type':'MultiPolygon','coordinates':multi(prov['Tierra del Fuego'])+malv}
paises={ISO[f['properties']['ADM0_A3']]:f['geometry'] for f in get(N+'ne_50m_admin_0_countries.geojson') if f['properties']['ADM0_A3'] in ISO}
paises['Argentina']={'type':'MultiPolygon','coordinates':multi(paises['Argentina'])+malv}
save('provincias',prov); save('paises',paises); save('fronteras',{**prov,**{p:paises[p] for p in P5}})
juego('provincias','Provincias','¿Qué provincia está resaltada?','provincias',[(n,[n]+ALIAS.get(n,[])) for n in P])
juego('capitales','Capitales','¿Cuál es la capital de la provincia resaltada?','provincias',[(n,[c]+([CORTO[n]] if n in CORTO else [])) for n,c in P.items() if c])
import shapely
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
local=lambda n:json.load(open(f'datos/{n}.geojson'))['features']
COD=dict(zip('02 06 10 14 18 22 26 30 34 38 42 46 50 54 58 62 66 70 74 78 82 86 90 94'.split(),[CABA,'Buenos Aires','Catamarca','Córdoba','Corrientes','Chaco','Chubut','Entre Ríos','Formosa','Jujuy','La Pampa','La Rioja','Mendoza','Misiones','Neuquén','Río Negro','Salta','San Juan','San Luis','Santa Cruz','Santa Fe','Santiago del Estero','Tucumán','Tierra del Fuego']))
def red(c): return [c[0],max(c[1],-85)] if isinstance(c[0],(int,float)) else [red(x) for x in c]
def limpio(g): g=mapping(g); return {'type':g['type'],'coordinates':red(json.loads(json.dumps(g['coordinates'])))}
dep={}
for f in local('departamentos'):
    q=f['properties']; dep.setdefault(COD[q['in1'][:2]],{})[q['nam']]=f['geometry']
oficial={p:shapely.coverage_union_all([shape(g) for g in d.values()]) for p,d in dep.items()}
assert len(oficial)==24
po={p:limpio(g) for p,g in oficial.items()}
argentina=unary_union(list(oficial.values()))
# Los vecinos se recortan contra el límite del IGN para que no haya franjas ni superposiciones.
for f in get(N+'ne_10m_admin_0_countries.geojson'):
    c=ISO.get(f['properties']['ADM0_A3'])
    if c in P5: paises[c]=limpio(shape(f['geometry']).buffer(0).simplify(.01).difference(argentina))
save('provincias',po); save('fronteras',{**po,**{p:paises[p] for p in P5}})
paises['Argentina']=limpio(unary_union(list(oficial.values()))); save('paises',paises)
for i,(p,d) in enumerate(sorted(dep.items())):
    if p==CABA: continue
    save(f'dep{i}',{n:limpio(shape(g)) for n,g in d.items()})
    juego(f'dep-{key(p)}','Departamentos y partidos','¿Qué departamento o partido está resaltado?',f'dep{i}',[(n,[n]) for n in d],sub=p)
loc={}
for f in local('localidades'):
    q=f['properties']; loc[(COD[q['provincia']['id']],key(q['nombre']))]=(q['nombre'],f['geometry'])
cab={}
for f in get(R+'mgaitan/departamentos_argentina/master/departamentos-argentina.json'):
    q=f['properties']; p=K.get(key(q['provincia'])); x=loc.get((p,key(q.get('cabecera'))))
    if x and p!=CABA: cab.setdefault(p,{})[x[0]]=x[1]
for i,p in enumerate(sorted(cab)):
    save(f'ciu{i}',cab[p]); juego(f'ciu-{key(p)}','Ciudades cabecera','¿Qué ciudad está marcada?',f'ciu{i}',[(n,[n]) for n in cab[p]],sub=p)
rutas={}
for f in local('rutas'):
    n=str(f['properties']['rtn']).lstrip('0')
    if n.isdigit(): rutas.setdefault(n,[]).extend(f['geometry']['coordinates'] if f['geometry']['type']=='MultiLineString' else [f['geometry']['coordinates']])
largo=lambda n:sum(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for l in rutas[n] for a,b in zip(l,l[1:]))
top=sorted(rutas,key=largo,reverse=True)[:40]
save('rutas',{n:{'type':'MultiLineString','coordinates':rutas[n]} for n in top})
juego('rutas','Rutas nacionales','¿Qué número tiene la ruta resaltada?','rutas',[(n,[n,'RN '+n,'Ruta '+n,'Ruta nacional '+n]) for n in top])
BONITO={key(w):w for w in ['Agronomía','Constitución','Núñez','San Nicolás','Villa Ortúzar','Villa Pueyrredón','Villa General Mitre','Vélez Sarsfield','San Cristóbal','La Boca','La Paternal','Monserrat']}
BONITO.update({'boca':'La Boca','paternal':'La Paternal','nunez':'Núñez'})
bar={}
for f in local('barrios'):
    n=f['properties']['nombre']; bar[BONITO.get(key(n),n.title().replace(' Del ',' del '))]=f['geometry']
save('barrios',bar)
juego('barrios','Barrios porteños','¿Qué barrio está resaltado?','barrios',[(n,[n]+([n[3:]] if n.startswith('La ') else [])+(['Villa General Mitre'] if 'Gral' in n else [])) for n in bar])
pop=get(N+'ne_10m_populated_places_simple.geojson')
def dentro(x,y,g):
    t=False
    for poli in multi(g):
        r=poli[0]
        for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
            if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: t=not t
    return t
for f in pop:
    q=f['properties']
    if q['adm0name']=='Argentina': q['adm1name']=next((n for n,g in prov.items() if dentro(*f['geometry']['coordinates'],g)),None)
def ciudades(filtro,n):
    l=sorted([f for f in pop if filtro(f['properties']) and f['properties']['name'] not in ('Yacuíba','Doctor Pedro P. Peña')],key=lambda f:-f['properties']['pop_max'])[:n]
    return {f['properties']['name']:f['geometry'] for f in l}
nom_borde=lambda f:f['properties'].get('name') in ('Paraná','Uruguay','Paraguay','Pilcomayo','Iguazu','Iguaçu')
cerca=argentina.buffer(.3)
def lineas(archivo,nombres):
    d={}
    for f in get(N+archivo):
        g=f['geometry']; n=key(f['properties'].get('name'))
        if not g: continue
        c=json.dumps(g['coordinates']); xy=re.findall(r'\[(-?[\d.]+), (-?[\d.]+)',c)
        if not shape(g).intersects(cerca): continue
        for nom in nombres:
            if n in (key(nom),'lago'+key(nom),'lake'+key(nom)):
                poly='Polygon' in g['type']
                parts=multi(g) if poly else (g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']])
                d.setdefault(nom,['MultiPolygon' if poly else 'MultiLineString',[]])[1].extend(parts)
    return {k:{'type':t,'coordinates':c} for k,(t,c) in d.items()}
agua=lineas('ne_10m_rivers_lake_centerlines.geojson',['Paraná','Uruguay','Paraguay','Pilcomayo','Bermejo','Salado','Colorado','Negro','Chubut','Santa Cruz','Limay','Neuquén','Desaguadero','Dulce','Deseado','Iguazu'])
agua.update(lineas('ne_10m_lakes.geojson',['Mar Chiquita','Argentino','Viedma','Nahuel Huapi','Buenos Aires','Colhué Huapí','Musters']))
def limite(provs,otros,caja):
    ring=lambda g:{tuple(p) for poli in multi(g) for p in poli[0]}
    ajenos=set().union(*(ring(f['geometry']) for f in adm if f['properties']['adm0_a3'] in otros))
    partes=[]
    for n in provs:
        for poli in multi(prov[n]):
            t=[]
            for x,y in poli[0]:
                if (x,y) in ajenos and caja[0]<x<caja[1] and caja[2]<y<caja[3]: t.append([x,y])
                else:
                    if len(t)>1: partes.append(t)
                    t=[]
            if len(t)>1: partes.append(t)
    assert partes,provs
    return {'type':'MultiLineString','coordinates':partes}
agua['Paraguay']=limite(['Formosa','Chaco'],['PRY'],(-59,-57.4,-27.4,-25.1))
agua['Iguazú']=limite(['Misiones'],['BRA'],(-54.65,-53.8,-25.75,-25.4))
agua.pop('Iguazu',None)
from shapely.ops import linemerge
for k,g in agua.items():
    if g['type']=='MultiLineString': agua[k]=mapping(linemerge(g['coordinates']))
    agua[k]=json.loads(json.dumps(agua[k]))
save('agua',agua); juego('agua','Ríos y lagos','¿Qué río o lago está resaltado?','agua',[(n,[n]) for n in agua])
for id,t,c,s in [('relieve','Relieve','¿Qué cerro o volcán está marcado?','Aconcagua,-70.01,-32.65;Ojos del Salado,-68.54,-27.11;Monte Pissis,-68.8,-27.75;Mercedario,-70.11,-31.98;Tupungato,-69.77,-33.36;Domuyo,-70.43,-36.64;Lanín,-71.5,-39.64;Fitz Roy,-73.04,-49.27;Champaquí,-64.95,-31.98;Llullaillaco,-68.54,-24.72;Nevado de Cachi,-66.38,-24.94;Bonete,-68.76,-28.02;Famatina,-67.8,-29.0;Chañi,-65.7,-24.06;Tronador,-71.89,-41.16;Payún Matrú,-69.2,-36.42'),
 ('parques','Parques nacionales','¿Qué parque nacional está marcado?','Iguazú,-54.3,-25.65;Los Glaciares,-73.1,-50.0;Nahuel Huapi,-71.5,-41.0;Talampaya,-67.9,-29.8;El Palmar,-58.3,-31.85;Calilegua,-64.85,-23.65;Los Alerces,-71.75,-42.8;Lihué Calel,-65.6,-38.0;Iberá,-57.2,-28.2;Tierra del Fuego,-68.5,-54.8;El Leoncito,-69.3,-31.8;Los Cardones,-65.9,-25.2;Sierra de las Quijadas,-67.0,-32.5;Pre-Delta,-60.65,-32.15;Copo,-61.9,-25.9;Chaco,-59.6,-26.85;Baritú,-64.65,-22.55;El Rey,-64.65,-24.7;Río Pilcomayo,-58.2,-25.05;Monte León,-68.95,-50.3;Perito Moreno,-72.1,-47.9;Laguna Blanca,-70.35,-39.05;Los Arrayanes,-71.65,-40.83;Lago Puelo,-71.65,-42.15;San Guillermo,-69.35,-29.1;Campos del Tuyú,-56.85,-36.35;Mburucuyá,-58.1,-28.02;Quebrada del Condorito,-64.75,-31.65;Patagonia,-71.9,-46.95;El Impenetrable,-61.1,-25.0;Ansenuza,-62.7,-30.6;Aconquija,-65.9,-27.2;Traslasierra,-65.3,-31.2')]:
    d={a:pt(float(x),float(y)) for a,x,y in (v.split(',') for v in s.split(';'))}
    save(id,d); juego(id,t,c,id,[(n,[n]) for n in d])
cer=[f for f in local('cerros') if f['properties']['gna'] in ('Cerro','Volcán','Nevado','Monte','Pico') and f['geometry']['coordinates'][1]>-55.2]
json.dump({'type':'FeatureCollection','features':[feat(f['properties']['fna'],f['geometry']) for f in cer if f['properties']['fna']]},open('public/cerros.json','w'),ensure_ascii=False,separators=(',',':'))
relieve=json.load(open('public/relieve.json'))['features']; sin=[]
for f in relieve:
    n=f['properties']['id']; x,y=f['geometry']['coordinates']
    d=lambda c:(c['geometry']['coordinates'][0]-x)**2+(c['geometry']['coordinates'][1]-y)**2
    EQ={'Fitz Roy':'Monte Fitz Roy o Chaltén','Llullaillaco':'Cerro de Llullaillaco','Bonete':'Cerro Bonete Chico','Chañi':'Nevado de Chañi'}
    c=[c for c in cer if (key(n) in (key(c['properties']['nam']),key(c['properties']['fna'])) or c['properties']['fna']==EQ.get(n)) and d(c)<1]
    if c: f['geometry']=min(c,key=d)['geometry']
    else: sin.append(n)
save('relieve',{f['properties']['id']:f['geometry'] for f in relieve})
pn={}
for f in local('areas'):
    q=f['properties']; g=q['gna'] or ''
    if 'Parque Nacional' in g or 'Parque y Reserva Nacional' in g: pn.setdefault(q['nam'].strip(),[]).append(shape(f['geometry']).buffer(0))
save('parques',{n:limpio(unary_union(g)) for n,g in pn.items()})
J[:]=[j for j in J if j['id']!='parques']
juego('parques','Parques nacionales','¿Qué parque nacional está resaltado?','parques',[(n,[n]) for n in pn])
print('cerros',len(cer),'sin coincidencia',sin,'parques',len(pn),list(pn))
V='Países limítrofes'
juego('vecinos','Países','¿Qué país está resaltado?','paises',[(n,[n]) for n in P5],V)
juego('capvec','Capitales vecinas','¿Cuál es la capital del país resaltado?','paises',list(zip(P5,[['Santiago','Santiago de Chile'],['Sucre','La Paz'],['Asunción'],['Brasilia'],['Montevideo']])),V)
F={'Chile':'Jujuy,Salta,Catamarca,La Rioja,San Juan,Mendoza,Neuquén,Río Negro,Chubut,Santa Cruz,Tierra del Fuego','Bolivia':'Jujuy,Salta','Paraguay':'Salta,Formosa,Chaco,Corrientes,Misiones','Brasil':'Misiones,Corrientes','Uruguay':'Entre Ríos,Corrientes,Buenos Aires,'+CABA}
for p,l in F.items(): juego(f'fro-{p}','Fronteras',f'Provincia que limita con {p}','fronteras',[(n,[n]+ALIAS.get(n,[]),p) for n in l.split(',')],V,p)
for code,p in list(ISO.items())[:5]:
    d={};items=[]
    for f in adm:
        q=f['properties']
        if q['adm0_a3']!=code: continue
        n=q.get('name_es') or q['name']; d[n]=f['geometry']
        alt={n,q['name']}; alt|={re.sub(r'^(Región Metropolitana de|Región del?|Departamento del?|Estado del?) ','',a) for a in alt}
        items.append((n,sorted(alt,key=lambda a:a!=n)))
    save(f'int{code}',d); juego(f'int-{p}','Por dentro','¿Qué división está resaltada?',f'int{code}',items,V,p)
    c=ciudades(lambda q:q['adm0_a3']==code,10); save(f'cv{code}',c)
    juego(f'cv-{p}','Ciudades vecinas','¿Qué ciudad está marcada?',f'cv{code}',[(n,[n]) for n in c],V,p)
json.dump(J,open('public/juegos.json','w'),ensure_ascii=False,separators=(',',':'))
print({j['id']:len(j['items']) for j in J if not j['sub']}, len(J), sum(len(d) for d in dep.values()))
