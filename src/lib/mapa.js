// Estilo cartográfico compartido: relleno y contorno son capas separadas.
export const tipo=n=>['in',['geometry-type'],['literal',[n,'Multi'+n]]];
export const fuente=data=>({type:'geojson',data,tolerance:.1,maxzoom:12});
export const trazo={'line-join':'round','line-cap':'round'};
