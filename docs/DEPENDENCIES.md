# Dependencies

*(Español: [DEPENDENCIES.es.md](DEPENDENCIES.es.md))*

## What the scripts bring, and in which version

`preparar.ps1` fetches the game's project at that exact commit, and checks every other file by its SHA-256.

| | Version |
|---|---|
| [SAT-R/sa2](https://github.com/SAT-R/sa2), the game's project | commit `393357f7`, of 2026-07-21. **No license** |
| [SDL](https://github.com/libsdl-org/SDL) | 2.32.10, from its sources: `compilar.ps1` builds it for the console, and it is the one in the package. zlib |
| SDL, for the PC | 2.30.3, already built. The project needs it for its PC version, and it does not go in the package |
| [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) | 20260616, with clang 22.1.8. Only the compiler and the linker are used |
| [MSYS2](https://www.msys2.org/) | The installer of 2026-12-16, in `C:\sonic\msys64`; if you already have one, it is not touched |
| In that MSYS2: GCC, make, libpng and pkgconf | The ones of the day: MSYS2 does not let a version be fixed. The day this was checked, GCC 16.2.0 |

## What you put

| | |
|---|---|
| Visual Studio 2022 | With **Desktop development with C++** and **Universal Windows Platform tools**. From it come the console's libraries and headers, and `makeappx` and `signtool` |
| Git | Any recent version |
| Python | 3.8 or newer. Nothing is installed in it |
| PowerShell | The **5.1** that Windows ships. The commands carry `-ExecutionPolicy Bypass` because a Windows as it comes does not run scripts |
| Your own ROM | *Sonic Advance 2*, American, SHA-1 `7bcd6a07af7c894746fa28073fe0c0e34408022d`; or *Sonic Advance*, European, SHA-1 `eb00f101af23d728075ac2117e27ecd8a4b4c3e9` |
| An Xbox | In **Developer Mode**, with a user signed in |
