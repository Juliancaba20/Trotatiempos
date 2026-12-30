<script>
import {Map,Marker,LngLatBounds} from 'maplibre-gl';
let {juegos,cerrar}=$props();
const CAPAS=[['Provincias',id=>id==='provincias','#1f3a4d'],['Departamentos y partidos',id=>id.startsWith('dep-'),'#7a5c99'],['Ciudades cabecera',id=>id.startsWith('ciu-'),'#b4531f'],['Rutas nacionales',id=>id==='rutas','#b2182b'],['Ríos y lagos',id=>id==='agua','#2b7bba'],['Relieve',id=>id==='relieve','#6b4a2b'],['Todos los cerros',id=>id==='cerros','#8d6e63'],['Parques nacionales',id=>id==='parques','#2f7d4f'],['Barrios porteños',id=>id==='barrios','#c2185b'],['Países limítrofes',id=>id==='vecinos','#555555'],['Divisiones de países vecinos',id=>id.startsWith('int-'),'#8a6d00'],['Ciudades de países vecinos',id=>id.startsWith('cv-'),'#00796b']];
let ver=$state(['Provincias']), mapa, marcas=[], rotulos=[];
const cache={};
const capital=$derived(Object.fromEntries(juegos.find(j=>j.id==='capitales')?.items.map(i=>[i.id,i.nombres[0]])??[]));
function centro(g){const b=new LngLatBounds(),v=c=>typeof c[0]==='number'?c[1]>-60&&b.extend(c):c.forEach(v);v(g.coordinates);return b.isEmpty()?null:b.getCenter()}
// Muestra los nombres que entran sin superponerse; al acercar aparecen los demás.
function rotular(){
  marcas.forEach(m=>m.remove());marcas=[];const usados=[],vista=mapa.getBounds();
  for(const r of rotulos){
    if(!vista.contains(r.p))continue;
    const {x,y}=mapa.project(r.p),w=r.n.length*6+10;
    if(usados.some(u=>Math.abs(u.x-x)<(u.w+w)/2&&Math.abs(u.y-y)<16))continue;
    usados.push({x,y,w});
    const e=document.createElement('span');e.className='rotulo';e.textContent=r.n;e.style.color=r.c;
    marcas.push(new Marker({element:e}).setLngLat(r.p).addTo(mapa));
    if(marcas.length>=250)break;
  }
}
async function mostrar(){
  const fs=[];rotulos=[];
  for(const [titulo,es,color] of CAPAS.filter(c=>ver.includes(c[0]))){
    for(const j of [...juegos,{id:'cerros',items:[{mapa:'cerros'}]}].filter(j=>es(j.id))){
      const archivo=j.items[0].mapa;
      const d=await (cache[archivo]??=fetch(`/${archivo}.json`).then(r=>r.json()));
      for(const f of d.features){
        const id=f.properties.id,p=centro(f.geometry);
        fs.push({...f,properties:{c:color}});
        if(p)rotulos.push({p,c:color,n:titulo==='Rutas nacionales'?'RN '+id:titulo==='Provincias'&&capital[id]?`${id} (cap. ${capital[id]})`:id});
      }
    }
  }
  mapa.getSource('x').setData({type:'FeatureCollection',features:fs});rotular();
}
function crear(nodo){
  mapa=new Map({container:nodo,attributionControl:false,center:[-64,-38],zoom:3.2,style:{version:8,sources:{},layers:[{id:'mar',type:'background',paint:{'background-color':'#a9c9d3'}}]}});
  mapa.on('load',()=>{
    mapa.addSource('base',{type:'geojson',data:'/paises.json',tolerance:.1});
    mapa.addSource('x',{type:'geojson',data:{type:'FeatureCollection',features:[]}});
    mapa.addLayer({id:'base',type:'fill',source:'base',paint:{'fill-color':'#f1ecdb'}});
    const t=n=>['in',['geometry-type'],['literal',[n,'Multi'+n]]],c=['get','c'];
    mapa.addLayer({id:'areas',type:'fill',source:'x',filter:t('Polygon'),paint:{'fill-color':c,'fill-opacity':.12}});
    mapa.addLayer({id:'bordes',type:'line',source:'x',filter:t('Polygon'),paint:{'line-color':c,'line-width':1}});
    mapa.addLayer({id:'lineas',type:'line',source:'x',filter:t('LineString'),paint:{'line-color':c,'line-width':2.5}});
    mapa.addLayer({id:'puntos',type:'circle',source:'x',filter:t('Point'),paint:{'circle-color':c,'circle-radius':4}});
    mapa.on('moveend',rotular);mostrar();
  });
  return {destroy(){mapa.remove()}};
}
</script>
<div class="explorar">
  <aside>
    <button onclick={cerrar}>Volver a los juegos</button>
    <h2>Qué ver</h2>
    {#each CAPAS as [t,,c]}<label style:color={c}><input type="checkbox" value={t} bind:group={ver} onchange={mostrar}> {t}</label>{/each}
    <small>Acerque el mapa para ver más nombres.</small>
  </aside>
  <div class="mapa" use:crear></div>
</div>
<style>
.explorar{position:fixed;inset:0;display:flex;background:#f7f4ea;color:#1f3a4d;z-index:5}
aside{width:250px;box-sizing:border-box;padding:16px;overflow:auto;display:flex;flex-direction:column;gap:8px}
.mapa{flex:1}
</style>
