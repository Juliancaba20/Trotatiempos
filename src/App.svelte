<script>
import Inicio from './Inicio.svelte';
import Explorar from './Explorar.svelte';
import {Map, LngLatBounds, setWorkerUrl} from 'maplibre-gl';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import 'maplibre-gl/dist/maplibre-gl.css';
import {Marker} from 'maplibre-gl';
import {tipo,fuente,trazo} from './lib/mapa.js';
import {leer,guardar} from './lib/almacen.js';
import {acierta,mezclar,sumarRacha,rachaVigente} from './lib/motor.js';
setWorkerUrl(workerUrl);
let enMenu=$state(true);
let explorando=$state(false);
let racha=$state({ultimo:'',actual:0,mejor:0}), records=$state({});
let st=$state({aciertos:0,partidas:0,faltas:{}}), op=$state({siluetas:true,zoom:true,sonido:true}), omitidos=$state([]), cargado=$state(false), marcas=[], audio;
Promise.all([leer('racha',racha),leer('records',{}),leer('st',st),leer('op',op)]).then(x=>{[racha,records,st,op]=x;cargado=true});
const clave=i=>`${i.mapa}|${i.id}|${i.consigna}`;
const anotar=()=>guardar('st',$state.snapshot(st));
function tono(f){if(!op.sonido)return;audio??=new AudioContext();const o=audio.createOscillator(),g=audio.createGain();o.frequency.value=f;g.gain.value=.08;o.connect(g).connect(audio.destination);o.start();o.stop(audio.currentTime+.12)}
const logros=$derived([['Primer acierto',st.aciertos>0],['100 aciertos',st.aciertos>=100],['1000 aciertos',st.aciertos>=1000],['Racha de 7 días',racha.mejor>=7],['Racha de 30 días',racha.mejor>=30],['10 récords',Object.keys(records).length>=10]].filter(l=>l[1]).map(l=>l[0]));
const repasar=()=>{const l=Object.values($state.snapshot(st.faltas));if(l.length)empezar({id:'repaso',items:l.slice(0,30)})};
function opcion(){guardar('op',$state.snapshot(op));pintar()}
let juegos=$state([]), juego=$state(null), cola=$state([]), hechos=$state([]), texto=$state(''), seg=$state(0), fin=$state(''), listo=$state(false);
let mapa, datos, actual, inicio, reloj, entrada;
const cache={};
const objetivo=$derived(cola[0]);
const hora=s=>`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
const cargar=n=>cache[n]??=fetch(`/${n}.json`).then(r=>r.json());
const familias=g=>Object.values(Object.groupBy(juegos.filter(j=>j.grupo===g),j=>j.titulo));
cargar('juegos').then(j=>juegos=j);

function crear(nodo){
  mapa=new Map({container:nodo,attributionControl:false,style:{version:8,sources:{},layers:[{id:'mar',type:'background',paint:{'background-color':'#a9c9d3'}}]},center:[-64,-40],zoom:2.6});
  mapa.on('load',()=>{
    for(const [id,n] of [['base','paises'],['d','provincias']]) mapa.addSource(id,fuente(`/${n}.json`));
    mapa.addLayer({id:'base',type:'fill',source:'base',paint:{'fill-color':'#e4dfcd'}});
    mapa.addLayer({id:'costas',type:'line',source:'base',layout:trazo,paint:{'line-color':'#8a8a7a','line-width':1}});
    mapa.addLayer({id:'formas',type:'fill',source:'d',filter:tipo('Polygon'),paint:{'fill-color':'#f7f4ea'}});
    mapa.addLayer({id:'limites',type:'line',source:'d',filter:tipo('Polygon'),layout:trazo,paint:{'line-color':'#1f3a4d','line-width':['interpolate',['linear'],['zoom'],2,.6,8,1.6]}});
    mapa.addLayer({id:'lineas',type:'line',source:'d',filter:tipo('LineString'),layout:trazo,paint:{'line-width':4}});
    mapa.addLayer({id:'puntos',type:'circle',source:'d',filter:tipo('Point'),paint:{'circle-radius':8,'circle-stroke-width':2,'circle-stroke-color':'#1f3a4d'}});
    mapa.setProjection({type:'globe'});
    listo=true;
  });
  return {destroy(){mapa.remove();clearInterval(reloj)}};
}
async function pintar(){
  const o=objetivo;
  if(o&&o.mapa!==actual){actual=o.mapa;datos=await cargar(actual);mapa.getSource('d').setData(datos)}
  const color=['case',['==',['get','id'],o?.id??''],'#f2b705',['==',['get','id'],o?.ctx??''],'#e59a7a',['in',['get','id'],['literal',omitidos.filter(h=>h.mapa===actual).map(h=>h.id)]],'#b2182b',['in',['get','id'],['literal',hechos.filter(h=>h.mapa===actual).map(h=>h.id)]],'#2b7bba',op.siluetas?'#f7f4ea':'rgba(0,0,0,0)'];
  for(const [capa,p] of [['formas','fill-color'],['lineas','line-color'],['puntos','circle-color']])mapa.setPaintProperty(capa,p,color);
  mapa.setPaintProperty('limites','line-opacity',op.siluetas?1:0);
  mapa.setPaintProperty('puntos','circle-stroke-width',['case',['==',['get','id'],o?.id??''],2,op.siluetas?2:0]);
  if(!datos)return;
  marcas.forEach(m=>m.remove());marcas=[];
  for(const h of [...hechos,...omitidos]){
    const g=h.mapa===actual&&datos.features.find(f=>f.properties.id===h.id);if(!g)continue;
    const c=new LngLatBounds(), v=x=>typeof x[0]==='number'?x[1]>-60&&c.extend(x):x.forEach(v);v(g.geometry.coordinates);
    if(c.isEmpty())continue;
    const e=document.createElement('span');e.className='rotulo';e.textContent=h.nombres[0];
    marcas.push(new Marker({element:e}).setLngLat(c.getCenter()).addTo(mapa));
  }
  const f=datos.features.filter(f=>f.properties.id===o?.id||f.properties.id===o?.ctx);
  const b=new LngLatBounds(), ver=c=>typeof c[0]==='number'?c[1]>-60&&b.extend(c):c.forEach(ver);
  (f.length&&f[0].geometry.type!=='Point'?f:datos.features).forEach(f=>ver(f.geometry.coordinates));
  if(!b.isEmpty()&&(op.zoom||!hechos.length))mapa.fitBounds(b,{padding:80,maxZoom:8,duration:600});
}
function empezar(j){
  if(!listo||!cargado||!j)return;
  enMenu=false;
  st.partidas++;anotar();omitidos=[];
  juego=j;cola=mezclar(j.items);hechos=[];texto='';fin='';seg=0;inicio=Date.now();actual=null;
  clearInterval(reloj);reloj=setInterval(()=>seg=Math.floor((Date.now()-inicio)/1000),250);
  pintar();setTimeout(()=>entrada?.focus());
}
const granMapa=()=>empezar({id:'gran',items:mezclar(juegos.flatMap(j=>j.items)).slice(0,30)});
function probar(enter=false){
  if(!objetivo||!acierta(texto,objetivo.nombres,enter))return;
  st.aciertos++;delete st.faltas[clave(objetivo)];anotar();tono(880);
  hechos=[...hechos,objetivo];cola=cola.slice(1);texto='';
  racha=sumarRacha(racha);guardar('racha',$state.snapshot(racha));
  if(!cola.length){
    clearInterval(reloj);seg=Math.floor((Date.now()-inicio)/1000);
    const r=records[juego.id];
    if(r===undefined||seg<r){records[juego.id]=seg;guardar('records',$state.snapshot(records));fin=`Completado en ${hora(seg)}. Nuevo récord personal.`}
    else fin=`Completado en ${hora(seg)}. Su récord es ${hora(r)}.`;
  }
  pintar();entrada?.focus();
}
function saltear(){st.faltas[clave(objetivo)]=$state.snapshot(objetivo);anotar();tono(220);cola=[...cola.slice(1),cola[0]];texto='';pintar();entrada?.focus()}
function terminar(){clearInterval(reloj);fin=`Partida terminada. Faltaban: ${cola.map(i=>i.nombres[0]).join(', ')}.`;for(const i of $state.snapshot(cola))st.faltas[clave(i)]=i;anotar();omitidos=cola;cola=[];pintar()}
const record=id=>records[id]===undefined?'Sin récord':'Récord '+hora(records[id]);
</script>


{#if explorando}<Explorar {juegos} cerrar={()=>explorando=false}/>{/if}
{#if enMenu}<Inicio {juegos} {listo} {records} racha={{actual:rachaVigente(racha),mejor:racha.mejor}} {st} {logros} {op} {opcion} {granMapa} {repasar} jugar={empezar} explorar={()=>explorando=true}/>{/if}
<main inert={enMenu}>
<header>
  <button onclick={()=>{clearInterval(reloj);enMenu=true}}>← Menú</button>
  <h1>{juego?.titulo??juego?.items?.[0]?.consigna??'Trotatiempo'}{juego?.sub?`: ${juego.sub}`:''}</h1>
  {#if juego}<progress max={juego.items.length} value={hechos.length} aria-label="Avance"></progress><b>{hechos.length}/{juego.items.length}</b><b>{hora(seg)}</b>{/if}
  <span>Racha: {rachaVigente(racha)}</span>
</header>
<section>
  <div class="mapa" use:crear></div>
  <footer>
  {#if !juego}<p>Elija un juego para comenzar.</p>
  {:else if fin}<p>{fin}</p><button onclick={()=>empezar(juego)}>Jugar de nuevo</button>
  {:else}
    <p>{objetivo?.consigna}</p>
    <input bind:this={entrada} bind:value={texto} aria-label="Respuesta" autocomplete="off" spellcheck="false" oninput={()=>probar()} onkeydown={e=>e.key==='Enter'&&probar(true)}>
    <button onclick={saltear} disabled={cola.length<2}>Saltear</button>
    <button onclick={terminar}>Terminar</button>
  {/if}
  </footer>
</section>
</main>

<style>
main{display:flex;flex-direction:column;height:100vh}
header{display:flex;align-items:center;gap:16px;padding:10px 16px;background:var(--carta);box-shadow:var(--sombra);z-index:1}
h1{font-size:20px;flex:1}
progress{width:20%;accent-color:var(--sol)}
section{flex:1;display:flex;flex-direction:column;min-height:0}
.mapa{flex:1}
footer{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:12px 20px;max-height:30vh;overflow:auto}
footer p{width:100%;margin:0}
footer input{flex:1;font-size:22px}
</style>
