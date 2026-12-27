# -*- coding: utf-8 -*-
"""Compila Sonic Advance 2 (o el primero) para la consola: con clang y el ABI de Visual C++, y enlazado con ld.lld.

Lo lanza compilar.ps1, que antes compila el juego para el PC y carga el entorno «store» de Visual Studio. Sin él, INCLUDE y LIB
apuntarían a las bibliotecas de escritorio y el programa no valdría para la consola.

El método: no se toca el sistema de compilación del proyecto ni se mantiene otro. Se le pregunta a su propio Makefile qué haría
(«make -n») y cada orden se traduce a la de la consola. Su cadena tiene tres pasos por archivo, y se dan los tres:

  .c   cpp -> preproc -> gcc -S -> as          =>   clang -E -> preproc -> clang -c
  .s   preproc -> cpp -> as                    =>   preproc -> clang -E -> as

`preproc` es una herramienta del proyecto y no se puede saltar: convierte los INCBIN_U8 en literales de C, y así es como los
datos del juego acaban dentro del programa, sin ninguna ROM que acompañar; y resuelve los `.include` de los datos y las canciones.
"""
import argparse
import os
import shlex
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# --- lo que pasa compilar.ps1 -------------------------------------------------------------------------------------------
_op = argparse.ArgumentParser(description="Compila el juego para la consola. Lo lanza compilar.ps1.")
_op.add_argument("--juego", choices=("sa2", "sa1"), required=True)
_op.add_argument("--arbol", type=Path, required=True, help="el proyecto del juego, ya compilado para el PC")
_op.add_argument("--llvm", type=Path, required=True, help="llvm-mingw, con clang 22")
_op.add_argument("--msys", type=Path, required=True, help="el MSYS2 con el que se compiló para el PC")
_op.add_argument("--sdl2", type=Path, required=True, help="las fuentes de SDL2, ya compiladas para la consola")
_op.add_argument("--ordenes", type=Path, required=True, help="lo que contestó «make -n»")
OPCIONES = _op.parse_args()

JUEGO = OPCIONES.juego
SRC = OPCIONES.arbol.resolve()
ORDENES = OPCIONES.ordenes
CLANG = OPCIONES.llvm / "bin" / "clang.exe"
CLANGXX = OPCIONES.llvm / "bin" / "clang++.exe"
LLD = OPCIONES.llvm / "bin" / "ld.lld.exe"
LLVMLIB = OPCIONES.llvm / "bin" / "llvm-lib.exe"
RESOURCE_DIR = next((OPCIONES.llvm / "lib" / "clang").iterdir())
SDL2_INC = OPCIONES.sdl2 / "include"
SDL2_LIB = OPCIONES.sdl2 / "VisualC-WinRT" / "x64" / "Release" / "SDL-UWP"
# El ensamblador de los datos y las canciones sigue siendo el de GNU, a propósito: ver compila_s().
GNU_AS = OPCIONES.msys / "ucrt64" / "bin" / "as.exe"
# Las herramientas del proyecto se compilaron con ese MSYS2 y piden sus bibliotecas.
os.environ["PATH"] += os.pathsep + str(GNU_AS.parent)

# Una carpeta de objetos por juego: los dos tienen los mismos nombres (src/core.o…), compilados con un GAME distinto.
OUT = SRC / "build-uwp" / JUEGO
PREPROC = SRC / "tools" / "preproc" / "preproc.exe"
TARGET = "x86_64-pc-windows-msvc"
PLATAFORMA = "sdl_win32"                   # el nombre que preproc espera

# --- lo que se añade a cada archivo --------------------------------------------------------------------------------------
DEFS_UWP = [
    "-DWINAPI_FAMILY=WINAPI_FAMILY_APP",   # las cabeceras esconden lo que una app de la consola no puede usar
    "-D_WIN32_WINNT=0x0A00",
    "-D_CRT_SECURE_NO_WARNINGS",
    "-D__WINRT__",                         # SDL2 lo usa para elegir su backend WinRT
    "-DSDL_MAIN_HANDLED",                  # el WinMain lo pone uwp/uwp_entry.cpp, no SDL2main
    "-DSA2_UWP=1",                         # deja fuera lo que solo vale en escritorio
    # SDL_endian.h define _m_prefetch a mano, por un problema de Clang 11; en clang 22 viene con el compilador y redefinirlo es
    # un error en C++. SDL solo lo hace si no está la guarda de la cabecera de clang: basta con declararla.
    "-D__PRFCHWINTRIN_H",
]

# Opciones de GCC que aquí no significan nada o que solo estorban. -Werror se quita a propósito: es otro compilador, con otros
# avisos. -masm=intel es para la salida en ensamblador, que aquí no se usa: se compila a objeto.
FUERA = {"-Werror", "-masm=intel", "-x", "c", "-S", "-w", "-mwin32"}

# Lo que en la consola se sustituye entero: input.c lee el mando con XInput, que allí no existe.
SUSTITUIR = {
    "src/platform/shared/input.c": "uwp/input_uwp.c",
}


def norm(p):
    return str(p).replace("\\", "/")


def lee_ordenes():
    """Las opciones del preprocesador, las del compilador y la lista de objetos, leídas de lo que contestó «make -n»."""
    lineas = ORDENES.read_text(encoding="utf-8", errors="replace").splitlines()

    cppflags, ccflags, objetos = None, None, None
    for ln in lineas:
        s = ln.strip()
        if cppflags is None and s.startswith("cpp ") and " -o " in s:
            toks = shlex.split(s, posix=False)
            flags, i = [], 1
            while i < len(toks):
                t = toks[i]
                if t == "-o":
                    i += 2
                    continue
                if t.endswith((".c", ".cc")):
                    i += 1
                    continue
                # La SDL2 de escritorio: aquí va la de la consola.
                if t.startswith("-I") and "SDL2" in t:
                    i += 1
                    continue
                flags.append(t)
                i += 1
            cppflags = flags
        if ccflags is None and "| gcc " in s and " -S " in s:
            toks = shlex.split(s.split("| gcc ", 1)[1], posix=False)
            flags, i = [], 0
            while i < len(toks):
                t = toks[i]
                if t == "-o":
                    i += 2
                    continue
                if t in FUERA or t == "-":
                    i += 1
                    continue
                flags.append(t)
                i += 1
            ccflags = flags
        if objetos is None and s.startswith("cd build/") and " && gcc " in s:
            objetos = [t for t in shlex.split(s, posix=False) if t.endswith(".o")]

    if not (cppflags and ccflags and objetos):
        raise SystemExit(f"error: en {ORDENES} no están las órdenes que se esperaban")
    return cppflags, ccflags, objetos


def fuente_de(obj):
    """build/<plat>/<juego>/src/foo.o -> src/foo.c ; data|sound/... -> .s"""
    rel = norm(obj)
    if rel.startswith("src/"):
        c = SRC / (rel[:-2] + ".c")
        if c.exists():
            return c, "c"
        cc = SRC / (rel[:-2] + ".cc")
        if cc.exists():
            return cc, "cc"
        return None, None
    s = SRC / (rel[:-2] + ".s")
    if s.exists():
        return s, "s"
    return None, None


def syscalls():
    """La lista SYSCALLS del Makefile de libagbsyscall, que ocupa varias líneas."""
    lineas = (SRC / "libagbsyscall" / "Makefile").read_text(encoding="utf-8",
                                                            errors="replace").splitlines()
    i = next(n for n, l in enumerate(lineas) if l.startswith("SYSCALLS"))
    nombres = []
    while True:
        l = lineas[i]
        sigue = l.rstrip().endswith("\\")
        nombres += l.rstrip().rstrip("\\").split(":=")[-1].split()
        i += 1
        if not sigue:
            break
    return nombres


def corre(argv, entrada=None):
    return subprocess.run(argv, input=entrada, capture_output=True, cwd=str(SRC))


def compila_c(fuente, obj, cppflags, ccflags):
    """clang -E  ->  preproc  ->  clang -c"""
    i = OUT / (obj[:-2] + ".i")
    i.parent.mkdir(parents=True, exist_ok=True)
    salida = OUT / obj
    salida.parent.mkdir(parents=True, exist_ok=True)

    argv = ([str(CLANG), f"--target={TARGET}", "-E"] + cppflags + DEFS_UWP
            + ["-I", str(SDL2_INC), "-I", str(SRC / "uwp")]
            + incs_sistema() + [str(fuente), "-o", str(i)])
    r = corre(argv)
    if r.returncode != 0:
        return r.returncode, r.stderr.decode("utf-8", "replace"), salida

    r = corre([str(PREPROC), norm(i), PLATAFORMA, ""])
    if r.returncode != 0:
        return r.returncode, r.stderr.decode("utf-8", "replace"), salida

    argv = ([str(CLANG), f"--target={TARGET}", "-fms-runtime-lib=dll", "-g", "-gcodeview"]
            + ccflags + DEFS_UWP + ["-c", "-x", "c", "-", "-o", str(salida)])
    r2 = corre(argv, entrada=r.stdout)
    return r2.returncode, r2.stderr.decode("utf-8", "replace"), salida


def compila_s(fuente, obj, cppflags):
    """preproc  ->  clang -E  ->  as

    Los datos y las canciones son ensamblador GNU de puros datos (.incbin, .byte, .quad): ni una instrucción de ARM, que es lo
    que hace posible este port. Aun así no los ensambla clang, por una razón concreta: cada canción abre con un alias a un símbolo
    que vive en otro objeto y luego emite un puntero a ese alias. El ensamblador de clang escribe ese símbolo en la sección 0 de
    COFF, y el enlazador lo rechaza: «should not refer to special section 0». El `as` de GNU lo deja como una relocalización
    normal. No hay contrapartida: son objetos sin código, y los de los dos ensambladores se enlazan igual.
    """
    salida = OUT / obj
    salida.parent.mkdir(parents=True, exist_ok=True)

    r = corre([str(PREPROC), norm(fuente), PLATAFORMA, ""])
    if r.returncode != 0:
        return r.returncode, r.stderr.decode("utf-8", "replace"), salida

    # El preprocesado lo hace clang y no el cpp de GNU, que por una tubería falla sin decir nada. En ensamblador los dos hacen lo
    # mismo: resolver los #if y los #define.
    argv = ([str(CLANG), f"--target={TARGET}", "-E", "-x", "assembler-with-cpp"]
            + cppflags + DEFS_UWP + ["-"])
    r = corre(argv, entrada=r.stdout)
    if r.returncode != 0:
        return r.returncode, r.stderr.decode("utf-8", "replace"), salida

    # -I sound: las canciones hacen `.include "MPlayDef.s"` relativo a esa carpeta.
    argv = [str(GNU_AS), "-I", "sound", "-o", str(salida), "-"]
    r2 = corre(argv, entrada=r.stdout)
    return r2.returncode, r2.stderr.decode("utf-8", "replace"), salida


def compila_extra(fuente, obj, cppflags, ccflags, defines=(), extra=()):
    """Compilación directa, sin preproc: las fuentes propias del port, que no tienen datos que expandir, y los .cc del juego, que
    en su Makefile tampoco pasan por él.
    """
    salida = OUT / obj
    salida.parent.mkdir(parents=True, exist_ok=True)
    es_cxx = Path(fuente).suffix in (".cpp", ".cc")
    argv = ([str(CLANGXX if es_cxx else CLANG), f"--target={TARGET}", "-fms-runtime-lib=dll",
             "-g", "-gcodeview"]
            + [f for f in ccflags if f != "-Wimplicit"] + cppflags + DEFS_UWP + list(defines)
            + list(extra)
            + ["-I", str(SDL2_INC), "-I", str(SRC / "uwp")]
            + incs_sistema()
            + ["-c", str(fuente), "-o", str(salida)])
    r = corre(argv)
    return r.returncode, r.stderr.decode("utf-8", "replace"), salida


_INCS = None


def incs_sistema():
    """Las cabeceras de clang van delante de las de Visual Studio: el emmintrin.h de Visual C++ solo declara las intrínsecas SSE2,
    que su compilador resuelve por su cuenta, y el de clang las define. En el otro orden salen cientos de símbolos sin dueño.
    """
    global _INCS
    if _INCS is None:
        _INCS = ["-isystem", str(RESOURCE_DIR / "include")]
        for d in os.environ.get("INCLUDE", "").split(";"):
            if d.strip():
                _INCS += ["-isystem", d.strip()]
    return _INCS


def main():
    if os.environ.get("VSCMD_ARG_app_plat") != "UWP":
        raise SystemExit("error: falta el entorno «store» de Visual Studio: esto lo lanza compilar.ps1")

    cppflags, ccflags, objetos = lee_ordenes()
    print(f"objetos del juego: {len(objetos)}")

    trabajos = []
    sin_fuente = []
    for obj in objetos:
        rel = norm(obj)
        sust = SUSTITUIR.get(rel[:-2] + ".c")
        if sust:
            trabajos.append(("extra", SRC / sust, rel))
            continue
        fuente, tipo = fuente_de(obj)
        if fuente is None:
            sin_fuente.append(rel)
        elif tipo == "cc":
            trabajos.append(("cxx", fuente, rel))
        else:
            trabajos.append(("c" if tipo == "c" else "s", fuente, rel))

    # Y además: la entrada de la consola y las llamadas al sistema de la GBA, que en el proyecto son una biblioteca aparte. Es un
    # solo .c que se compila una vez por llamada, con -D L_<nombre>=1, porque cada función está detrás de su propio #if:
    # compilado de una sola vez sale un objeto vacío.
    trabajos.append(("extra", SRC / "uwp" / "uwp_entry.cpp", "uwp/uwp_entry.o"))
    for nombre in syscalls():
        trabajos.append(("syscall", SRC / "libagbsyscall" / "libagbsyscall.c",
                         f"libagbsyscall/{nombre}.o"))

    if sin_fuente:
        raise SystemExit(f"error: no aparece el código de {len(sin_fuente)} objetos: {sin_fuente[:6]}")
    print(f"a compilar: {len(trabajos)}")

    defs_juego = [f'-DSA2_UWP_GAME_NAME="{JUEGO}"']

    def haz(t):
        clase, fuente, obj = t
        if clase == "c":
            rc, err, sal = compila_c(fuente, obj, cppflags, ccflags)
        elif clase == "s":
            rc, err, sal = compila_s(fuente, obj, cppflags)
        elif clase == "syscall":
            # El nombre del objeto es el de la llamada: libagbsyscall/ArcTan2.o -> -D L_ArcTan2=1
            rc, err, sal = compila_extra(fuente, obj, cppflags, ccflags, defs_juego,
                                         (f"-DL_{Path(obj).stem}=1",))
        elif clase == "cxx":
            # Las mismas que en el Makefile
            rc, err, sal = compila_extra(fuente, obj, cppflags, ccflags, defs_juego,
                                         ("-fno-rtti", "-fno-exceptions", "-std=c++11"))
        else:
            rc, err, sal = compila_extra(fuente, obj, cppflags, ccflags, defs_juego,
                                         ("-std=c++17",) if Path(fuente).suffix == ".cpp" else ())
        return (obj, str(fuente), rc, err, sal)

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        resultados = list(ex.map(haz, trabajos))
    mal = [r for r in resultados if r[2] != 0]
    print(f"compilados {len(resultados) - len(mal)} de {len(resultados)} en {time.time() - t0:.0f} s")
    if mal:
        for r in mal:
            print(f"\n--- {r[1]}\n{r[3]}")
        raise SystemExit(f"error: {len(mal)} archivos no compilan")
    enlaza([r[4] for r in resultados])


def archiva_syscalls(objetos):
    """Las llamadas al sistema de la GBA, en una biblioteca, que es como las enlaza el proyecto.

    Sueltas chocan entre sí y con el juego: VBlankIntrWait también la define sdl2.c, y ArcTan está en dos objetos. De una biblioteca,
    el enlazador solo saca lo que hace falta.
    """
    lib = OUT / "libagbsyscall.lib"
    r = subprocess.run([str(LLVMLIB), f"/OUT:{lib}"] + [str(o) for o in objetos], capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        raise SystemExit(f"error: llvm-lib no ha hecho {lib}\n{r.stdout}{r.stderr}")
    return lib


def enlaza(todos):
    objetos = [o for o in todos if "libagbsyscall" not in str(o)]
    lib = archiva_syscalls([o for o in todos if "libagbsyscall" in str(o)])
    exe = OUT / f"{JUEGO}.exe"
    opciones = ["/nologo", "/machine:x64", "/subsystem:windows", "/APPCONTAINER",      # la consola exige este último
                "/manifest:no", "/opt:ref", "/DEBUG", f"/PDB:{exe.with_suffix('.pdb')}", f"/out:{exe}"]
    # Sin la barra final: entre comillas se comería la que las cierra, y las rutas de LIB vienen así.
    rutas = [d.strip() for d in os.environ.get("LIB", "").split(";") if d.strip()] + [str(SDL2_LIB)]
    opciones += [f"/libpath:{d.rstrip(chr(92))}" for d in rutas]
    opciones += [str(o) for o in objetos]
    opciones += [str(lib), "SDL2.lib", "WindowsApp.lib", "OneCore.lib", "runtimeobject.lib",
                 # el CRT «store», el único que la consola admite en una app
                 "msvcrt.lib", "msvcprt.lib", "vcruntime.lib", "ucrt.lib"]
    # En un archivo: son más de quinientos objetos, y no caben en una línea de órdenes de Windows.
    respuesta = OUT / "enlace.rsp"
    respuesta.write_text("\n".join(f'"{o}"' if " " in o else o for o in opciones), encoding="utf-8")
    r = subprocess.run([str(LLD), "-flavor", "link", f"@{respuesta}"], capture_output=True, text=True, errors="replace")
    print((r.stdout or "") + (r.stderr or ""))
    if r.returncode != 0:
        raise SystemExit("error: no enlaza")
    print(f"{exe}: {exe.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
