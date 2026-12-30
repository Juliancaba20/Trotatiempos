// SQLite dentro de la app; localStorage al probar en el navegador.
let db;
async function base(){
  if(!('__TAURI_INTERNALS__' in window))return null;
  return db??=(async()=>{const {default:D}=await import('@tauri-apps/plugin-sql');const d=await D.load('sqlite:trotatiempo.db');await d.execute('CREATE TABLE IF NOT EXISTS datos(k TEXT PRIMARY KEY,v TEXT)');return d})();
}
export async function leer(k,def){
  try{const d=await base();const v=d?(await d.select('SELECT v FROM datos WHERE k=$1',[k]))[0]?.v:localStorage.getItem(k);return v?JSON.parse(v):def}catch{return def}
}
export async function guardar(k,x){
  const v=JSON.stringify(x);
  try{const d=await base();d?await d.execute('INSERT INTO datos(k,v) VALUES($1,$2) ON CONFLICT(k) DO UPDATE SET v=$2',[k,v]):localStorage.setItem(k,v)}catch(e){console.error(e)}
}
