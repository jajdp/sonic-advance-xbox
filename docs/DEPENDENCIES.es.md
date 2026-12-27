# Dependencias

*(English: [DEPENDENCIES.md](DEPENDENCIES.md))*

## Lo que traen los guiones, y en qué versión

`preparar.ps1` baja el proyecto del juego en ese commit exacto, y comprueba cada uno de los demás archivos por su SHA-256.

| | Versión |
|---|---|
| [SAT-R/sa2](https://github.com/SAT-R/sa2), el proyecto del juego | commit `393357f7`, del 2026-07-21. **Sin licencia** |
| [SDL](https://github.com/libsdl-org/SDL) | 2.32.10, desde sus fuentes: `compilar.ps1` la compila para la consola, y es la que va en el paquete. zlib |
| SDL, para el PC | 2.30.3, ya compilada. La necesita el proyecto para su versión de PC, y no va en el paquete |
| [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) | 20260616, con clang 22.1.8. Solo se usan el compilador y el enlazador |
| [MSYS2](https://www.msys2.org/) | El instalador del 2026-12-16, en `C:\sonic\msys64`; si ya tienes uno, no se toca |
| En ese MSYS2: GCC, make, libpng y pkgconf | Los del día: MSYS2 no deja fijar la versión. El día que se comprobó esto, GCC 16.2.0 |

## Lo que pones tú

| | |
|---|---|
| Visual Studio 2022 | Con **Desktop development with C++** y **Universal Windows Platform tools**. De ahí salen las bibliotecas y las cabeceras de la consola, y `makeappx` y `signtool` |
| Git | Cualquier versión reciente |
| Python | 3.8 o más nuevo. No se instala nada en él |
| PowerShell | La **5.1** que trae Windows. Las órdenes llevan `-ExecutionPolicy Bypass` porque un Windows recién puesto no ejecuta guiones |
| Tu propia ROM | *Sonic Advance 2*, la americana, SHA-1 `7bcd6a07af7c894746fa28073fe0c0e34408022d`; o *Sonic Advance*, la europea, SHA-1 `eb00f101af23d728075ac2117e27ecd8a4b4c3e9` |
| Una Xbox | En **modo desarrollador**, con un perfil iniciado |
