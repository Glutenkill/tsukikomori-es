# Tsukikomori — Traducción al castellano

Traducción no oficial al castellano de **Tsukikomori** (晦-つきこもり), novela sonora de terror de Pandora Box publicada por Banpresto para Super Famicom en 1996.

- Traducción al español: **Glutenkill**
- Versión: **1.0** (diciembre de 2026)
- Hecha directamente desde el japonés.

| | |
|---|---|
| ![Título y créditos](capturas/titulo-y-creditos.png) | ![Capturas del juego](capturas/juego.png) |

## Qué está traducido

- Prólogo, menús, ajustes, guardar, cargar y borrar
- Elección de narrador y teclado latino para el nombre y el apellido (hasta 8 letras cada uno)
- Las seis historias de la noche, con cualquiera de los seis narradores y todas sus ramas
- Todos los desenlaces
- Logotipo del título y créditos finales

Para que funcione en español se ha rehecho el motor de texto: el original se lee en vertical y de derecha a izquierda, y ahora va en horizontal, con letra proporcional, tildes, ñ, ¿ y ¡. Las fichas de guardado también están en horizontal y la ROM se ha ampliado de 4 a 8 MB (ExHiROM).

## Cómo aplicar el parche

Este repositorio no incluye ninguna ROM: tienes que conseguir la tuya de forma legal.

1. Comprueba tu ROM japonesa:

| ROM | Tamaño | CRC32 | SHA-1 |
|---|---|---|---|
| `Tsukikomori (Japan).sfc` (original, sin cabecera) | 4.194.304 bytes | `41ADF18F` | `da07af2af6f9d57fc65861703e18dbf61937e962` |

2. Aplica `parche/Tsukikomori-ES-v1.0.bps` con [Floating IPS](https://www.smwcentral.net/?p=section&a=details&id=11474) u otro programa para parches BPS.
3. El resultado debe ocupar 8.388.608 bytes y tener el CRC32 `4258E02C`.

## Estado

Versión completa. Probada en emulador: snes9x (libretro), snes9x2010 y snes9x2005. No funciona en snes9x2002, que no admite ExHiROM, y no se ha probado en una consola real. Las partidas guardadas de la versión japonesa no son compatibles.

Algunos finales malos vuelven de golpe a la pantalla de título, igual que en el original. Si ves un fallo, abre una *issue* con una captura, el emulador que usas y las opciones que elegiste.

## Cambios

Ver [CAMBIOS.md](CAMBIOS.md). Vídeo de presentación en `video/`.

## Estructura

- `parche/` — parche BPS.
- `guion/` — texto en castellano, por dirección del guion original.
- `motor.asm` — motor de texto horizontal proporcional (asar).
- `tools/` — herramientas de extracción, compilación, revisión y gráficos.
- `arte/` — logotipo, rótulos y licencias de las letras usadas.

## Créditos

- Traducción al castellano: **Glutenkill**, con ayuda de Claude (IA) en la traducción y la parte técnica
- Juego original: Pandora Box / Banpresto
- Ensamblador: [asar](https://github.com/RPGHacker/asar)
- Fuente: basada en la Helvetica de mapa de bits de X11 (Adobe / DEC)
- Letras del título y los créditos: Rock Salt, Kaushan Script y Merienda (licencias en `arte/`)

Traducción de aficionados, no oficial y sin ánimo de lucro, sin relación con los titulares de los derechos ni respaldo por su parte. Prohibida su venta.
