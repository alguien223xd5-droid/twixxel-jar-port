# Bahía Brava

Juego original de mundo abierto en 3D, en español. Corre en el navegador del celular y del computador, sin instalar nada. Pesa unos 41 MB en total, y cada equipo descarga solo las texturas de su calidad.

Es una ciudad, una historia, unos personajes y una música creados para este juego. No es una copia ni una modificación de otro juego.

## Qué trae

- Una isla de unos 2 km por 1,6 km con centro, barrio colonial, malecón, playa, puerto, zona industrial, urbanización, parque y cerros con carretera.
- Ocho misiones con historia, y además: servicio de taxi, tres contrarreloj, taller, tienda de carros, comida y 20 loros dorados escondidos.
- Nueve vehículos con física propia, golpes que deforman la lata, humo, chispas y marcas de llanta.
- Tráfico que respeta semáforos, peatones que cruzan, conversan y esquivan, y policía con cinco niveles: patrullas, retenes, agentes a pie y helicóptero.
- Día y noche, nubes, lluvia, tormenta y piso mojado.
- Cuatro emisoras con música original.
- La partida se guarda sola en el navegador.

## Cómo jugar

| Acción | Celular | Teclado | Mando |
| --- | --- | --- | --- |
| Moverse | Palanca izquierda | W A S D | Palanca izquierda |
| Mirar | Arrastrar a la derecha | Ratón | Palanca derecha |
| Subir o bajar del carro | Botón amarillo | E | Y |
| Acelerar / frenar | Pedales | W / S | Gatillos |
| Freno de mano / saltar | Botón | Espacio | A o RB / X |
| Correr | Botón | Shift | A |
| Golpear | Botón | F o clic | B |
| Acción (taxi, taller, tienda) | Botón de estrella | T | Cruceta arriba |
| Mapa / pausa | Arriba a la derecha | M / Esc | Start |

## Cómo publicarlo en internet con GitHub Pages

1. Entra a **Settings → Pages** en este repositorio.
2. En *Branch* elige la rama `bahia-brava` y la carpeta `/ (root)`, y guarda.
3. En un par de minutos GitHub muestra el enlace para jugar.

## Cómo abrirlo en un computador

El juego necesita un servidor local; no abre con doble clic. En esta carpeta:

```
python3 -m http.server 8000
```

Luego abre `http://localhost:8000`.

## Si va lento

Se ajusta solo, pero también puedes ir a **Pausa → Ajustes → Calidad gráfica**. *Baja* es para celulares sencillos, *Media* para celulares buenos, *Alta* y *Ultra* para computadores con tarjeta gráfica.

## Carpetas

- `js/` código del juego, sin compilar ni comprimir: `juego.js` une todo, `ciudad.js` arma la ciudad, `autos.js` la física, `trafico.js`, `peatones.js` y `policia.js` la vida de la calle, `misiones.js` la historia.
- `datos/` mapa y modelos 3D. `tex/` texturas en dos tamaños. `audio/` música y efectos.
- `herramientas/` programas que generaron el mapa, los modelos, las texturas y la música. No hacen falta para jugar. Algunos necesitan archivos de origen que no están aquí, como las texturas sueltas que `laminas.py` junta en láminas; `CREDITOS.md` dice de dónde salen. Si regeneras el mapa o los modelos, corre al final `node herramientas/empaca.mjs`.

Los créditos y licencias están en `CREDITOS.md`.
