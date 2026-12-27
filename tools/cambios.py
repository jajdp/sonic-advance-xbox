# -*- coding: utf-8 -*-
"""Pone en el código del juego los cambios que el port necesita. Se puede repetir: lo que ya está no lo toca.

    cambios.py <carpeta del proyecto>

El proyecto del juego no publica ninguna licencia, así que aquí no va ni una línea suya: cada sitio se busca por el nombre de
la función o de la biblioteca, y lo que había se conserva tal como estaba. Lo que solo vale en la consola queda detrás de
SA2_UWP, y la versión de PC sigue compilando.

  1. src/platform/pret_sdl/sdl2.c, tres cosas:
       · la consola no tiene XInput: el mando lo lee src/input_uwp.c;
       · la partida no se puede guardar junto al programa, que allí es de solo lectura: la ruta la da src/uwp_entry.cpp;
       · el contador de FPS, que se pinta sobre la imagen antes de enseñarla: src/contador_fps.h.
  2. La alineación de los arrays globales, en todo src/. Ver alinea().
"""
import os
import re
import sys
from pathlib import Path


def guarda(ruta, texto):
    provisional = ruta.with_name(ruta.name + ".tmp")
    provisional.write_bytes(texto.encode("utf-8", "surrogateescape"))
    os.replace(provisional, ruta)


def lee(ruta):
    return ruta.read_bytes().decode("utf-8", "surrogateescape")


def cambia(texto, patron, por, que):
    """Sustituye la única aparición de un patrón; si hay más o ninguna, el proyecto ha cambiado y es mejor pararse."""
    nuevo, n = re.subn(patron, por, texto, flags=re.M)
    if n != 1:
        raise SystemExit(f"error: {que}: aparece {n} veces y se esperaba una. ¿El proyecto está en otra versión?")
    return nuevo


def capa_de_consola(ruta):
    texto = lee(ruta)
    if "SA2_UWP" in texto:
        return False
    texto = cambia(texto, r"^#include <xinput\.h>$", r"#ifndef SA2_UWP\n\g<0>\n#endif", "la cabecera de XInput")
    texto = cambia(texto, r'^([ \t]*)ReadSaveFile\("[^"]*"\);$',
                   r"#ifdef SA2_UWP\n\1extern char *sa2_uwp_save_path(void);\n\1ReadSaveFile(sa2_uwp_save_path());\n#else\n\g<0>\n#endif",
                   "la apertura de la partida")
    texto = cambia(texto, r"^void VDraw\([^)]*\)(?!;)",
                   r'#ifdef SA2_UWP\n#include "../../../uwp/contador_fps.h"\n#endif\n\n\g<0>', "la función que enseña la imagen")
    texto = cambia(texto, r"^([ \t]*)gpsp_draw_frame\((\w+)\);$",
                   r"\g<0>\n#ifdef SA2_UWP\n\1FpsDibuja(\2);\n#endif", "la llamada que dibuja la imagen")
    guarda(ruta, texto)
    return True


ALINEADO = re.compile(r"\bALIGNED\(\s*\d+\s*\)\s*")
# Hasta el último ] que haya antes del = o del punto y coma.
DECLARADOR = re.compile(r"^(?P<antes>.*\])(?P<resto>\s*(?:=|;).*)$", re.S)


def alinea(linea):
    """Un array global: el atributo de alineación pasa a 16 y detrás del nombre.

    Un objeto global de 16 bytes o más, sin alineación declarada en su cabecera, clang lo da por alineado a 16 y lo escribe con
    movaps, que lo exige; el juego lo define a 4 o a 8, y el port se cerraba al arrancar con «Data misaligned» (0x80000002).

    Y va detrás porque «u8 ALIGNED(16) x[12]» lo entiende clang, pero GCC se lo aplica al tipo de cada elemento y rechaza el
    archivo. «u8 x[12] ALIGNED(16)» lo aplican los dos al array.

    No se tocan las cabeceras, donde el mismo atributo está dentro de estructuras y cambiaría su disposición, ni las declaraciones
    extern, que hablan de objetos que define otro.
    """
    if "ALIGNED(" not in linea or linea.strip().startswith("extern") or not re.search(r"\[[^\]]*\]", linea):
        return linea
    if re.search(r"\]\s*ALIGNED\(\s*16\s*\)", linea):
        return linea
    partes = DECLARADOR.match(ALINEADO.sub("", linea))
    return partes.group("antes") + " ALIGNED(16)" + partes.group("resto") if partes else linea


def main():
    fuentes = Path(sys.argv[1]) / "src"
    print("sdl2.c:", "puesto" if capa_de_consola(fuentes / "platform" / "pret_sdl" / "sdl2.c") else "ya estaba")
    archivos = definiciones = 0
    for ruta in sorted(fuentes.rglob("*.c")):
        texto = lee(ruta)
        if "ALIGNED(" not in texto:
            continue
        antes = texto.splitlines(keepends=True)
        despues = [alinea(linea) for linea in antes]
        cambiadas = sum(a != b for a, b in zip(antes, despues))
        if cambiadas:
            guarda(ruta, "".join(despues))
            archivos += 1
            definiciones += cambiadas
    print(f"alineación: {definiciones} definiciones en {archivos} archivos")


main()
