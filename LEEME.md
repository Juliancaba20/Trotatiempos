# Trotatiempo
Requisitos en Windows: Node.js LTS, Rust (rustup) y las "C++ Build Tools" de Visual Studio.

    npm install
    npm run app          (probar)
    npm run instalador   (genera el .exe en src-tauri/target/release/bundle/nsis)

La racha suma un día con al menos un acierto. El récord solo cuenta partidas completas.
Mapas: IGN (departamentos, provincias, rutas), Georef (localidades), Natural Earth (países, ríos) y barrios de Buenos Aires Data (CC BY 2.5 AR), cerros y áreas protegidas del IGN. Las capas reducidas están en datos/; regenerar con: pip install shapely, python scripts/datos.py

## Instalador sin instalar herramientas
Suba el contenido de esta carpeta a un repositorio de GitHub, abra Actions, "Instalador de Windows", Run workflow, y descargue el artefacto.
