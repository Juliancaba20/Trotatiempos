<script>
let {juegos,listo,records,racha,st,logros,op,opcion,jugar,granMapa,repasar,explorar}=$props();
let vista=$state('menu'), silueta=$state('');
fetch('/provincias.json').then(r=>r.json()).then(d=>{
  const anillo=r=>r.every(p=>p[1]>-56)?'M'+r.map(([x,y])=>`${((x+74)*7.6).toFixed(1)} ${((-21-y)*10).toFixed(1)}`).join('L')+'Z':'';
  silueta=d.features.flatMap(f=>(f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates).map(p=>anillo(p[0]))).join('');
});
const M={provincias:['Las 24 jurisdicciones',1],capitales:['La capital de cada provincia',2],'Departamentos y partidos':['Provincia por provincia',3],'Ciudades cabecera':['Ubique cada cabecera',3],rutas:['Las 40 rutas más extensas',3],barrios:['Los 48 barrios porteños',2],agua:['Ríos y lagos',2],relieve:['Cerros y volcanes',3],parques:['Áreas de los parques nacionales',3],vecinos:['Los cinco países limítrofes',1],capvec:['Sus capitales',1],Fronteras:['Provincias que limitan con cada país',2],'Por dentro':['Divisiones de cada país',3],'Ciudades vecinas':['Principales ciudades',2]};
const ICONO={formas:'M4 5l6-2 5 3 5-1v14l-6 2-5-3-5 1z',rutas:'M9 3L5 21M15 3l4 18M12 5v3M12 11v3M12 17v3',agua:'M3 9q4-4 9 0t9 0M3 16q4-4 9 0t9 0',relieve:'M2 20L9 7l4 7 3-4 6 10z',puntos:'M12 21s-7-6-7-11a7 7 0 0114 0c0 5-7 11-7 11zM12 8v4'};
const icono=id=>ICONO[id==='rutas'||id==='agua'||id==='relieve'?id:/ciu|cap|cv/.test(id)?'puntos':'formas'];
const grupos=g=>Object.values(Object.groupBy(juegos.filter(j=>j.grupo===g),j=>j.titulo));
const rec=id=>records[id]===undefined?'Sin récord':`Récord ${Math.floor(records[id]/60)}:${String(records[id]%60).padStart(2,'0')}`;
</script>
<div class="inicio">
{#if vista==='menu'}
  <section class="portada">
    <div>
      <p class="sobre">Geografía argentina y sus vecinos</p>
      <h1>Trotatiempo</h1>
      <p class="racha"><b>{racha.actual}</b> días de racha · mejor {racha.mejor}</p>
      <div class="acciones">
        <button class="principal" onclick={()=>vista='modos'}>Jugar</button>
        <button onclick={explorar} disabled={!juegos.length}>Explorar el mapa</button>
        <button onclick={()=>vista='progreso'}>Progreso</button>
        <button onclick={()=>vista='ajustes'}>Configuración</button>
        <button onclick={()=>vista='info'}>Acerca de</button>
      </div>
    </div>
    <svg viewBox="0 0 170 350" role="img" aria-label="Mapa de la Argentina"><path d={silueta}/></svg>
  </section>
{:else}
  <header><button onclick={()=>vista='menu'}>← Menú</button><h2>{{modos:'Elija una modalidad',progreso:'Su progreso',ajustes:'Configuración',info:'Acerca de'}[vista]}</h2></header>
  {#if vista==='modos'}
    <div class="acciones"><button class="principal" disabled={!listo||!juegos.length} onclick={granMapa}>Gran mapa: 30 al azar</button><button disabled={!listo||!Object.keys(st.faltas).length} onclick={repasar}>Repasar {Object.keys(st.faltas).length} pendientes</button></div>
    {#each ['Argentina','Países limítrofes'] as g}
      <h3>{g}</h3>
      <div class="tarjetas">{#each grupos(g) as f}
        {@const j=f[0]}{@const [desc,dif]=M[j.id]??M[j.titulo]??['',2]}
        <article>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d={icono(j.id)}/></svg>
          <h4>{j.titulo}</h4>
          <p>{desc}. Escriba el nombre del elemento resaltado.</p>
          <small aria-label="Dificultad {dif} de 3">{'●'.repeat(dif)}{'○'.repeat(3-dif)}</small>
          {#if f.length===1}<small>{rec(j.id)}</small><button disabled={!listo} onclick={()=>jugar(j)}>Jugar</button>
          {:else}<select disabled={!listo} aria-label="Elegir {j.titulo}" onchange={e=>jugar(f.find(x=>x.id===e.target.value))}><option value="">Elegir…</option>{#each f as x}<option value={x.id}>{x.sub} ({rec(x.id)})</option>{/each}</select>{/if}
        </article>{/each}
      </div>
    {/each}
  {:else if vista==='progreso'}
    <div class="tarjetas"><article><h4>{st.aciertos}</h4><p>aciertos</p></article><article><h4>{st.partidas}</h4><p>partidas</p></article><article><h4>{Object.keys(records).length}</h4><p>récords</p></article></div>
    <p>Logros: {logros.join(', ')||'todavía ninguno. Acierte un nombre para obtener el primero.'}</p>
  {:else if vista==='ajustes'}
    {#each [['siluetas','Ver siluetas'],['zoom','Acercamiento automático'],['sonido','Sonidos']] as [k,t]}<label><input type="checkbox" bind:checked={op[k]} onchange={opcion}> {t}</label>{/each}
  {:else}
    <p>Datos: Instituto Geográfico Nacional, Georef, Natural Earth y Buenos Aires Data (CC BY 2.5 AR).</p>
  {/if}
{/if}
</div>
<style>
.inicio{position:fixed;inset:0;z-index:4;overflow:auto;padding:32px clamp(16px,6vw,80px);background:radial-gradient(circle at 85% 15%,#74acdf55,transparent 55%),var(--papel)}
.portada{min-height:100%;display:flex;align-items:center;justify-content:space-between;gap:32px;flex-wrap:wrap}
.portada svg{height:min(80vh,640px);max-width:100%;filter:drop-shadow(var(--sombra))}
.portada path{fill:var(--celeste);stroke:var(--tinta);stroke-width:.5;stroke-linejoin:round}
h1{font-size:clamp(44px,8vw,88px)}
.sobre{color:var(--arcilla);font-weight:600;letter-spacing:.04em}
.racha b{font-size:32px;color:var(--arcilla)}
.acciones{display:flex;flex-wrap:wrap;gap:12px;max-width:420px}
.principal{background:var(--sol);color:#14324a;font-weight:700;width:100%}
header{display:flex;gap:16px;align-items:center;margin-bottom:24px}
h3{margin:28px 0 12px}
.tarjetas{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px}
article{display:flex;flex-direction:column;gap:8px;padding:18px;background:var(--carta);border-radius:var(--r);box-shadow:var(--sombra)}
article h4{margin:0;font:700 19px var(--titulo)}
article p{margin:0;flex:1;font-size:14px}
article svg{width:36px;fill:none;stroke:var(--arcilla);stroke-width:1.6;stroke-linejoin:round}
label{display:block;margin:10px 0}
</style>
