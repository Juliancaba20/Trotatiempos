<script>
import {Map, LngLatBounds, setWorkerUrl} from 'maplibre-gl';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import 'maplibre-gl/dist/maplibre-gl.css';
import {Marker} from 'maplibre-gl';
import {leer,guardar} from './lib/almacen.js';
import {acierta,mezclar,sumarRacha,rachaVigente} from './lib/motor.js';
setWorkerUrl(workerUrl);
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
    for(const [id,n] of [['base','paises'],['d','provincias']]) mapa.addSource(id,{type:'geojson',data:`/${n}.json`});
    const tipo=t=>['in',['geometry-type'],['literal',[t,'Multi'+t]]], poli=tipo('Polygon');
    mapa.addLayer({id:'base',type:'fill',source:'base',paint:{'fill-color':'#e4dfcd','fill-outline-color':'#8a8a7a'}});
    mapa.addLayer({id:'formas',type:'fill',source:'d',filter:poli,paint:{'fill-color':'#f7f4ea','fill-outline-color':'#1f3a4d'}});
    mapa.addLayer({id:'lineas',type:'line',source:'d',filter:tipo('LineString'),paint:{'line-width':4}});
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
  mapa.setPaintProperty('formas','fill-outline-color',op.siluetas?'#1f3a4d':'rgba(0,0,0,0)');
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


<main>
<aside>
  <h1>Trotatiempo</h1>
  <p class="racha"><b>{rachaVigente(racha)}</b> días de racha <small>Mejor: {racha.mejor}</small></p>
  <nav>
  {#each ['Argentina','Países limítrofes'] as g}
    <h2>{g}</h2>
    {#each familias(g) as f}
      {#if f.length===1}<button class:activo={juego?.id===f[0].id} disabled={!listo} onclick={()=>empezar(f[0])}>{f[0].titulo}<small>{record(f[0].id)}</small></button>
      {:else}<select disabled={!listo} aria-label={f[0].titulo} onchange={e=>{empezar(f.find(x=>x.id===e.target.value));e.target.value=''}}><option value="">{f[0].titulo}</option>{#each f as x}<option value={x.id}>{x.sub} ({record(x.id)})</option>{/each}</select>{/if}
    {/each}
  {/each}
    <button disabled={!listo||!juegos.length} onclick={granMapa}>Gran mapa<small>{record('gran')}</small></button>
    <button onclick={repasar} disabled={!listo||!Object.keys(st.faltas).length}>Repasar lo que faltó<small>{Object.keys(st.faltas).length} pendientes</small></button>
  </nav>
  <h2>Opciones</h2>
  {#each [['siluetas','Ver siluetas'],['zoom','Acercamiento automático'],['sonido','Sonidos']] as [k,t]}<label><input type="checkbox" bind:checked={op[k]} onchange={opcion}> {t}</label>{/each}
  <h2>Estadísticas</h2>
  <small>{st.aciertos} aciertos en {st.partidas} partidas</small>
  <small>Logros: {logros.join(', ')||'ninguno todavía'}</small>
</aside>
<section>
  <div class="mapa" use:crear></div>
  <footer>
  {#if !juego}<p>Elija un juego para comenzar.</p>
  {:else if fin}<p>{fin}</p><button onclick={()=>empezar(juego)}>Jugar de nuevo</button>
  {:else}
    <p>{objetivo?.consigna} <small>{hechos.length} de {juego.items.length}, {hora(seg)}</small></p>
    <input bind:this={entrada} bind:value={texto} aria-label="Respuesta" autocomplete="off" spellcheck="false" oninput={()=>probar()} onkeydown={e=>e.key==='Enter'&&probar(true)}>
    <button onclick={saltear} disabled={cola.length<2}>Saltear</button>
    <button onclick={terminar}>Terminar</button>
  {/if}
  </footer>
</section>
</main>

<style>
label{display:block;font-size:14px}
:global(.rotulo){font-size:11px;background:#fff;color:#1f3a4d;padding:0 4px;border-radius:3px;pointer-events:none}
@media (prefers-color-scheme:dark){:global(body){background:#14222e;color:#eee}aside,button,input,select{border-color:#9bb;color:#eee;background-color:#14222e}}
h2{font-size:14px;margin:10px 0 0}
select{font:inherit;padding:10px;border:1px solid #1f3a4d;background:#f7f4ea;color:inherit}
:global(body){margin:0;font-family:'Segoe UI',system-ui,sans-serif;background:#f7f4ea;color:#1f3a4d}
main{display:flex;height:100vh}
aside{width:230px;box-sizing:border-box;flex-shrink:0;overflow-x:hidden!important;padding:20px;border-right:3px double #1f3a4d;overflow:auto}
h1{font-family:Georgia,serif;font-size:26px;margin:0}
.racha b{font-size:44px;color:#b4531f;margin-right:6px}
small{display:block;font-size:13px;opacity:.75}
nav{display:grid;gap:8px;grid-template-columns:minmax(0,1fr)}
button{font:inherit;padding:10px 14px;border:1px solid #1f3a4d;background:none;color:inherit;cursor:pointer;text-align:left}
button.activo{background:#1f3a4d;color:#fff}
button:disabled{opacity:.4}
section{flex:1;display:flex;flex-direction:column;min-width:0}
.mapa{flex:1}
footer{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:12px 20px}
footer p{width:100%;margin:0}
footer input{flex:1;font-size:22px;padding:8px;border:2px solid #1f3a4d}
</style>
