# Cómo funciona

*(English: [HOW-IT-WORKS.md](HOW-IT-WORKS.md))*

## El camino, guion por guion

| Guion | Qué hace |
|---|---|
| `preparar.ps1` | Trae el proyecto del juego en un commit concreto, la SDL2 de escritorio con la que se compila, las fuentes de SDL2 para la consola, clang y un MSYS2 aparte con GCC. Después, `cambios.py` pone nuestros cambios en el proyecto |
| `compilar.ps1` | Comprueba tu ROM y compila el juego **dos veces**: primero para el PC, con GCC, que es como el proyecto convierte en datos la ROM y sus propios archivos; y después para la consola, con clang (`construir_uwp.py`). La primera vez compila también SDL2 |
| `empaquetar.ps1` | Pone en el manifiesto el nombre de tu certificado y la versión, dibuja las imágenes que falten (`mosaicos.py`), empaqueta y firma |

Lo que comparten está en `comun.ps1`: dónde va cada cosa, cómo se encuentra Visual Studio y cómo deja cada paso su registro.

## El método: preguntarle al proyecto cómo se compila

El proyecto tiene su propio Makefile, y cambia. Mantener otro para la consola sería perseguirlo siempre, así que no lo hay:
`compilar.ps1` le pregunta qué haría, con `make -n`, y `construir_uwp.py` lee en la respuesta las opciones del compilador y la
lista de los 521 objetos de los que se compone *Sonic Advance 2* (452 en *Sonic Advance*). Cada orden se traduce después:

| | En el PC | Para la consola |
|---|---|---|
| Código C | `cpp` → `preproc` → `gcc -S` → `as` | `clang -E` → `preproc` → `clang -c` |
| Datos y canciones | `preproc` → `cpp` → `as` | `preproc` → `clang -E` → `as` |

`preproc` es una herramienta del proyecto, y es la razón de que **el paquete no lleve ninguna ROM al lado**: escribe los datos del juego
en el código, como números, y acaban dentro del programa.

La consola quiere las convenciones de Visual C++, su biblioteca de C «store» y un programa marcado como `/APPCONTAINER`. El código del
proyecto quiere extensiones que Visual C++ no tiene. clang da las dos cosas a la vez, y lo enlaza `ld.lld`.

## Lo que cambia en el proyecto del juego

`SAT-R/sa2` **no tiene ninguna licencia**, así que aquí no se reproduce nada suyo, ni siquiera las líneas de contexto de un parche.
`cambios.py` hace los cambios buscando un puñado de nombres, y conserva lo que haya alrededor. Si el proyecto estuviera en otra versión y un
nombre no apareciera exactamente una vez, se para en vez de adivinar.

**En `src/platform/pret_sdl/sdl2.c`**, detrás de `SA2_UWP`, para que la versión de PC se siga compilando igual:

- **El mando.** El proyecto lo lee con XInput, y una app de la consola no lo tiene. La función que lo lee se sustituye entera por
  `src/input_uwp.c`, que da la misma respuesta a partir de SDL.
- **La partida.** El proyecto la abre junto al programa, y en la consola esa carpeta es de solo lectura. `src/uwp_entry.cpp` le da una
  ruta dentro de la carpeta propia de la app.
- **El contador de fotogramas**, `src/contador_fps.h`. Se pinta sobre la propia imagen del juego justo antes de enseñarla, porque no hay
  ninguna capa de texto en la que apoyarse.

**La alineación de los arrays globales**, en 40 definiciones de 20 archivos. Es lo que más costó. El juego pide algunos de sus arrays
alineados a 4 o a 8 bytes; clang da por alineado a 16 un objeto global de 16 bytes o más cuando su cabecera no dice otra cosa, y lo escribe
con `movaps`, una instrucción que lo exige. Que un array caiga en un múltiplo de 16 es cuestión de suerte, y el juego se cerraba nada más
abrirse con **`0x80000002`, «Data misaligned»**. Ahora piden 16. Y el atributo pasa al final de la declaración, detrás de los corchetes,
porque es el único sitio donde clang y GCC entienden lo mismo.

## Lo que añade este repositorio

- **`src/uwp_entry.cpp`**, la entrada. En la consola un programa no empieza en `main()`: el sistema crea una ventana y se la entrega. SDL hace
  todo ese baile si se le pide, y esto se lo pide. Además guarda la ruta de la partida, manda a un archivo lo que cuenta el juego —allí no
  hay terminal— y le dice a SDL que dé por atendido el «atrás» del botón **B**: la consola se lo manda a la app además del propio botón, y la
  cierra si nadie contesta.
- **`src/input_uwp.c`**, el mando, con los mismos botones que en el PC y uno más: allí la **B** del mando no hace nada, y aquí hace lo mismo
  que la **X**.
- **`tools/`** y **`package/`**: los guiones, y un manifiesto para cada juego.

## Dos cosas que estorban al compilar

**Las canciones pasan por el ensamblador de GNU, a propósito.** Cada canción abre con un alias a un símbolo que vive en otro archivo, y el
ensamblador de clang lo deja de una forma que el enlazador rechaza: `should not refer to special section 0`. El `as` de GNU lo deja como una
referencia normal, y sus objetos se enlazan con los de clang sin una queja: no llevan código, solo datos.

**Las cabeceras de clang van delante de las de Visual Studio.** El `emmintrin.h` de Visual C++ solo declara sus instrucciones vectoriales, que
luego resuelve su propio compilador; el de clang las define. En el otro orden, al enlazar salen cientos de símbolos sin dueño.

## Dos juegos de un solo proyecto

Se compilan desde el mismo árbol, con los mismos guiones, y cada uno tiene sus objetos, su programa, su manifiesto y su partida. Por eso está
siempre `-Juego`.

## Cómo se ha comprobado

El 2026-12-27 se siguieron los pasos 2, 3 y 5 de [INSTALL.es.md](INSTALL.es.md) desde una carpeta vacía, con las órdenes de esa página y en una
ventana que solo conocía Windows, Git, Python y Visual Studio. Con los dos juegos:

- **Bajar, compilar, empaquetar y firmar.** 15 minutos en total, en un PC de 24 hilos. Volver a ejecutar `preparar.ps1` no cambia nada.
- **El programa** mide lo mismo, byte a byte, que el que se ha jugado en las consolas, y sus datos son idénticos. Su código difiere en 139
  bytes de un millón, y todos son direcciones: se mueven porque el programa guarda la ruta de la carpeta en la que se compiló.
- **El paquete** lleva los mismos archivos que aquel. Las imágenes son las sencillas, y SDL2 es la misma versión, compilada con un Visual C++
  más nuevo.

**Los paquetes hechos ese día no se han instalado en una consola.** Los que se han jugado allí se compilaron el 2026-10-06, del mismo
commit.
