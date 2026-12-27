# Sonic Advance 2 y Sonic Advance en Xbox — el port UWP

Cómo coger la decompilación [sa2](https://github.com/SAT-R/sa2) de *Sonic Advance 2* y *Sonic Advance* (Game Boy Advance, 2002 y
2001) y hacerlos correr **en una Xbox Series X en modo desarrollador**, en pantalla ancha y sin nada más que subir: el juego viaja
entero dentro del paquete que compilas.

*(English: [README.md](README.md))*

No es una teoría: los dos se han jugado en dos Xbox Series X desde el 2026-09-16, con mando.

**Para compilarlo e instalarlo: [docs/INSTALL.es.md](docs/INSTALL.es.md)**, de una carpeta vacía al juego en la consola.

## En qué consola se ha probado

**Una Xbox Series X**, en modo desarrollador. Las dos consolas en las que se hizo y se probó son Series X, así que ese es el único
equipo del que habla lo que se afirma aquí.

**En una Series S no se ha probado nunca, ni una vez.** Es otra máquina: menos memoria para un juego y una GPU más floja. Puede que
funcione, que vaya más lento o que no arranque; aquí no se ha medido nada en ella. Si lo ejecutas en una Series S, lo que veas no es lo
que cuenta este README, y ninguna de sus cifras promete nada sobre esa consola.

## Lo que hay aquí

| | |
|---|---|
| `tools/` | Tres guiones que van de una carpeta vacía a un paquete firmado: bajan, compilan y empaquetan, con cada cosa en la versión exacta con la que se probó. Y los que usan por dentro: el que pone nuestros cambios en el proyecto del juego, el que traduce su compilación a la de la consola y el que dibuja las imágenes sencillas |
| `src/` | La entrada para la consola, el mando y el contador de fotogramas |
| `package/` | Un manifiesto para cada juego. No hay nada que editar en ellos |
| `docs/` | [El paso a paso](docs/INSTALL.es.md), [cómo funciona](docs/HOW-IT-WORKS.es.md), [las versiones exactas](docs/DEPENDENCIES.es.md) y [las imágenes del paquete](docs/ASSETS.es.md), en inglés y en español |

## Lo que **no** hay aquí

Ni ROM, ni programa compilado, ni paquete, ni imágenes, ni certificado de firma, ni **una sola línea del proyecto del juego**: no publica
ninguna licencia, así que los cambios que necesita los hace un guion que busca un puñado de nombres. Mira [`NOTICE.es.md`](NOTICE.es.md).

## Lo que necesitas antes

| | |
|---|---|
| Un PC | Con Windows 10 u 11, Git, Python 3 y Visual Studio 2022. [INSTALL.es.md](docs/INSTALL.es.md) dice qué partes |
| Tu propia ROM | *Sonic Advance 2*, la versión americana, o *Sonic Advance*, la europea. O las dos |
| Una Xbox | En modo desarrollador |

## Lo que hubo que resolver

Es lo que costó tiempo. Los guiones ya se ocupan de todo:

| | Síntoma | Arreglo |
|---|---|---|
| 1 | Se cierra nada más abrirse, con `0x80000002`, «Data misaligned» | clang escribe en los arrays del juego con instrucciones que los quieren en un múltiplo de 16, y el juego pide 4 u 8. Ahora 40 definiciones piden 16 |
| 2 | No responde el mando | El proyecto lo lee con XInput, que una app no tiene en la consola. `src/input_uwp.c` lo lee con SDL |
| 3 | No puede guardar | La partida se abría junto al programa, y allí esa carpeta es de solo lectura. Va a la carpeta propia de la app |
| 4 | Pulsar **B** cierra el juego | En la consola la B es también «atrás», y a la app que no contesta la cierra. `src/uwp_entry.cpp` hace que conteste SDL |
| 5 | Las canciones no enlazan: `should not refer to special section 0` | Pasan por el ensamblador de GNU en vez del de clang |
| 6 | La SDL2 de escritorio no se carga en la consola | Se compila el proyecto que la propia SDL2 trae para la consola, desde sus fuentes |

El detalle está en [HOW-IT-WORKS.es.md](docs/HOW-IT-WORKS.es.md), y [cómo se comprobó](docs/HOW-IT-WORKS.es.md#cómo-se-ha-comprobado).

## Créditos y licencia

**Casi nada de lo que hace que esto funcione es nuestro.** Este repositorio es una receta que junta el trabajo de otros; sin cualquiera de estas piezas no habría port.

| Qué hace | Quién lo hizo | Licencia |
|---|---|---|
| **[sa2](https://github.com/SAT-R/sa2)** — la decompilación de *Sonic Advance* y *Sonic Advance 2*, y su versión de PC | **SAT-R**: freshollie, JaceCear y colaboradores | no declara ninguna |
| **[gpSP](https://github.com/libretro/gpsp)** — dentro de ese proyecto, el código que dibuja la pantalla de la Game Boy Advance | **Exophase** y **David Guillen Fandos**, adaptado por **freshollie** | GPL, versión 2 o posterior |
| **[El port de PC de pokeemerald](https://github.com/Kurausukun/pokeemerald/tree/pc_port)** — dentro de ese proyecto, la capa que une el juego con SDL, y su sonido | **camthesaxman**, **Kurausukun**, **Pidgey** y **NT_x86** | no declara ninguna; allí se usa con su permiso |
| **[SDL](https://github.com/libsdl-org/SDL)** — ventana, mando y sonido en la consola | **Sam Lantinga** y los colaboradores de SDL | zlib |
| **[llvm-mingw](https://github.com/mstorsjo/llvm-mingw)** y **[MSYS2](https://www.msys2.org/)** — los compiladores. No van en el paquete | **Martin Storsjö**, y los colaboradores de MSYS2 | cada pieza, la suya |

**La entrada para la consola, los guiones y esta documentación** son de **Recompilaciones**, con [licencia MIT](LICENSE).

*Sonic Advance* y *Sonic Advance 2* son © SEGA / Sonic Team / Dimps. Este proyecto no tiene relación con ellos, con Microsoft ni con los
autores de los proyectos de arriba, y no distribuye nada que les pertenezca: mira [`NOTICE.es.md`](NOTICE.es.md). Los titulares de
derechos pueden escribir a **jajdpmail@gmail.com**.
