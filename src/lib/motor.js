export const limpiar = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'');
function distancia(a,b){let f=[...Array(b.length+1).keys()];for(let i=1;i<=a.length;i++){const g=[i];for(let j=1;j<=b.length;j++)g[j]=Math.min(g[j-1]+1,f[j]+1,f[j-1]+(a[i-1]!==b[j-1]));f=g}return f[b.length]}
// Sin Enter solo vale el nombre exacto; con Enter se tolera un error de tipeo.
export function acierta(texto,nombres,conEnter=false){const t=limpiar(texto);return nombres.some(n=>{const l=limpiar(n);return t===l||(conEnter&&l.length>4&&!/\d/.test(l)&&distancia(t,l)<=1)})}
export const mezclar = l => {const c=[...l];for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]]}return c};
export const dia = (d=new Date()) => `${d.getFullYear()}-${d.getMonth()+1}-${d.getDate()}`;
export function sumarRacha(r,hoy=new Date()){if(r.ultimo===dia(hoy))return r;const ayer=new Date(hoy);ayer.setDate(ayer.getDate()-1);const actual=r.ultimo===dia(ayer)?r.actual+1:1;return{ultimo:dia(hoy),actual,mejor:Math.max(actual,r.mejor)}}
export function rachaVigente(r,hoy=new Date()){const ayer=new Date(hoy);ayer.setDate(ayer.getDate()-1);return r.ultimo===dia(hoy)||r.ultimo===dia(ayer)?r.actual:0}
