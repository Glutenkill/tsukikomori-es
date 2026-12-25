<div align="center">

# 🌑 TSUKIKOMORI
### 晦 - つきこもり · en español

**La noche del séptimo aniversario, alguien propone contar historias de miedo.**<br>
**Dicen que, si lo haces, el muerto vuelve.**

![Estado](https://img.shields.io/badge/estado-beta_6-orange)
![Plataforma](https://img.shields.io/badge/plataforma-Super_Famicom-8A2BE2)
![Idioma](https://img.shields.io/badge/idioma-espa%C3%B1ol-red)
![Guion](https://img.shields.io/badge/guion-57%25-yellow)
![Parche](https://img.shields.io/badge/parche-BPS-blue)

**⬇️ [Descargar el parche (beta 6)](tsukikomori-es-beta6.bps)**

![Título y créditos](capturas/titulo-y-creditos.png)

![Capturas del juego](capturas/juego.png)

</div>

---

## 🕯️ El juego

**Tsukikomori** es una novela sonora de terror creada por Pandora Box y publicada por Banpresto para Super Famicom en 1996, solo en Japón.

Yoko Maeda vuelve a la vieja casa familiar por el aniversario de la muerte de su abuela. De noche, unos cuantos parientes se encierran en una habitación que nadie usa y empiezan a contar historias. **Tú eliges quién habla, y tus respuestas cambian lo que ocurre.**

Actores digitalizados, ramas por todas partes y finales que van de lo espeluznante a lo absurdo.

Esta traducción está hecha **directamente desde el japonés**.

## 📊 Progreso

| Parte | Estado |
|:--|:--:|
| Prólogo | ✅ |
| Menús, ajustes, guardar, cargar y borrar | ✅ |
| Elección de narrador | ✅ |
| Teclado para el nombre | ✅ |
| Primera historia de la noche, con los seis narradores y todas sus ramas | ✅ |
| Segunda, tercera y cuarta historia de la noche, con los seis narradores y todas sus ramas | ✅ |
| Quinta y sexta historia | ⏳ |
| Desenlaces | ⏳ |
| Logotipo del título | ✅ |
| Créditos finales | ✅ |

> ⚠️ **Es una beta.** Se juega en español desde el prólogo hasta el final de la cuarta historia, elijas a quien elijas. A partir de ahí, el texto sigue en japonés.

El guion completo ronda los **890.000 caracteres japoneses**: más de mil páginas de libro en español. Esta beta cubre alrededor del **57 %**.

## 🔧 Qué hay bajo el capó

El original se lee **en vertical y de derecha a izquierda**. Para que funcionara en español hubo que rehacer el motor de texto:

- 📖 **Texto en horizontal**, con ajuste automático de línea y de página.
- 🔤 **Letra proporcional** con tildes, ñ, ¿ y ¡.
- ⌨️ **Teclado latino**, con hasta 8 letras para el nombre y 8 para el apellido.
- 💾 **Fichas de guardado** rediseñadas en horizontal.
- 📦 **ROM ampliada** de 4 a 8 MB (ExHiROM), con espacio para el guion entero.

## 🚀 Instalación

**1.** Consigue tu propia copia de la ROM japonesa y comprueba que coincide:

| | |
|:--|:--|
| **Archivo** | `Tsukikomori (Japan).sfc` |
| **Tamaño** | 4.194.304 bytes, sin cabecera |
| **CRC32** | `41ADF18F` |
| **SHA-1** | `da07af2af6f9d57fc65861703e18dbf61937e962` |

**2.** Descarga [`tsukikomori-es-beta6.bps`](tsukikomori-es-beta6.bps).

**3.** Aplícalo con Floating IPS u otro programa compatible con BPS.

**4.** Comprueba el resultado: 8 MB y CRC32 `32EF7C01`.

**5.** Apaga la luz y juega. 🌑

> 🚫 Este repositorio **no contiene la ROM** ni enlaces a ella. Por favor, no la pidas en las issues.

## 🎮 Compatibilidad

| Emulador | Resultado |
|:--|:--|
| snes9x (libretro) | ✅ Funciona |
| snes9x2010 | ✅ Funciona |
| snes9x2005 | ✅ Funciona |
| snes9x2002 | ❌ Pantalla en negro: no admite ExHiROM |
| Consola real | ❔ Sin probar |

Las partidas guardadas de la versión japonesa **no son compatibles**.

## ❓ Preguntas frecuentes

**El juego se ha puesto en japonés. ¿Es un fallo?**<br>
No. Has llegado a una historia que aún no está traducida.

**He vuelto de golpe al título. ¿Se ha colgado?**<br>
Tampoco. Algunos finales malos terminan así, igual que en el original.

**Me sale la pantalla en negro.**<br>
Revisa el CRC32 de la ROM y prueba con snes9x2010 o snes9x2005.

## 🐛 ¿Has encontrado un error?

Abre una [issue](../../issues) e incluye:

- Una captura de pantalla.
- El emulador que usas.
- Qué opciones elegiste hasta llegar ahí.

## 🙏 Créditos

| | |
|:--|:--|
| **Traducción al español** | Glutenkill |
| **Programación, herramientas y borrador** | Con ayuda de Claude (Anthropic) |
| **Juego original** | Pandora Box / Banpresto, 1996 |
| **Ensamblador** | [asar](https://github.com/RPGHacker/asar) |
| **Fuente** | Basada en la Helvetica de mapa de bits de X11 (Adobe / DEC) |
| **Letras del título y los créditos** | Rock Salt, Kaushan Script y Merienda (licencias en [`arte`](arte)) |

## ⚖️ Aviso legal

Proyecto de aficionados, gratuito y sin ánimo de lucro, sin relación con Pandora Box ni Banpresto. Todos los derechos del juego pertenecen a sus propietarios. **Prohibida la venta** de este parche o de cartuchos que lo incluyan.

---

<div align="center">

**Si te ha gustado, deja una ⭐ y cuéntaselo a alguien.**<br>
*Mejor de noche.*

</div>
