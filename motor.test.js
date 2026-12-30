import test from 'node:test';import a from 'node:assert';import {acierta,sumarRacha,rachaVigente} from './src/lib/motor.js';
test('nombres',()=>{a.ok(acierta('cordoba',['Córdoba']));a.ok(!acierta('Corriente',['Corrientes']));a.ok(acierta('Corriente',['Corrientes'],true));a.ok(!acierta('Chile',['China']))});
test('racha',()=>{let r={ultimo:'',actual:0,mejor:0};r=sumarRacha(r,new Date(2026,11,31));r=sumarRacha(r,new Date(2026,11,31));a.equal(r.actual,1);r=sumarRacha(r,new Date(2027,0,1));a.equal(r.actual,2);a.equal(rachaVigente(r,new Date(2027,0,3)),0)});
test('números sin tolerancia',()=>a.ok(!acierta('Ruta 9',['Ruta 3'],true)));
