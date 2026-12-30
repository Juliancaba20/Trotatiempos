# Auditoría y cambios
## Causa de los defectos cartográficos
- Cada departamento se simplificaba por separado (2165 huecos). Además la fuente del IGN trae huecos y solapes.
- Ahora: red de límites única, cobertura validada, simplificación compartida y provincias derivadas de ella.
- Contornos en capas de línea propias; vecinos recortados contra el límite del IGN; ríos sin descartar tramos.
- `python3 scripts/reducir.py && python3 scripts/datos.py && python3 scripts/validar.py`
## Deuda pendiente
- App.svelte concentra estado, mapa y partida: separar en servicios y componentes.
- Explorar.svelte duplica la creación del mapa.
- Ríos sobre Natural Earth 10m (bajo detalle): reemplazar por hidrografía del IGN.
- Falta: pantalla de resultados, animaciones, tests de interfaz y de regresión visual, medición de rendimiento.
