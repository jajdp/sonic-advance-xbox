# How it works

*(Español: [HOW-IT-WORKS.es.md](HOW-IT-WORKS.es.md))*

## The path, script by script

| Script | What it does |
|---|---|
| `preparar.ps1` | Fetches the game's project at one commit, the desktop SDL2 it is built with, the SDL2 sources for the console, clang and a MSYS2 of its own with GCC. Then `cambios.py` puts our changes in the project |
| `compilar.ps1` | Checks your ROM and builds the game **twice**: first for the PC, with GCC, which is how the project turns the ROM and its own files into data; then for the console, with clang (`construir_uwp.py`). The first time it also builds SDL2 |
| `empaquetar.ps1` | Puts your certificate's name and the version in the manifest, draws the images that are missing (`mosaicos.py`), and packs and signs |

What they share is in `comun.ps1`: where each thing goes, how Visual Studio is found, and how each step leaves its log.

## The method: ask the project how it is built

The project has its own Makefile, and it changes. Keeping a second one for the console would mean chasing it forever, so there is
none: `compilar.ps1` asks it what it would do, with `make -n`, and `construir_uwp.py` reads from the answer the compiler's options
and the list of the 521 objects *Sonic Advance 2* is made of (452 in *Sonic Advance*). Each order is then translated:

| | On the PC | For the console |
|---|---|---|
| C code | `cpp` → `preproc` → `gcc -S` → `as` | `clang -E` → `preproc` → `clang -c` |
| Data and songs | `preproc` → `cpp` → `as` | `preproc` → `clang -E` → `as` |

`preproc` is a tool of the project, and it is the reason why **the package has no ROM next to it**: it writes the game's data into
the code, as plain numbers, so they end up inside the program.

The console wants Visual C++'s conventions, its “store” C library and a program marked as `/APPCONTAINER`. The project's code wants
extensions that Visual C++ does not have. clang gives both things at once, and `ld.lld` links it.

## What changes in the game's project

`SAT-R/sa2` has **no license at all**, so nothing of it is reproduced here, not even the context lines of a patch. `cambios.py`
makes the changes by looking for a handful of names, and keeps whatever was around them. If the project were another version and a name
did not show up exactly once, it stops instead of guessing.

**In `src/platform/pret_sdl/sdl2.c`**, behind `SA2_UWP`, so that the PC version keeps building the same:

- **The controller.** The project reads it with XInput, and an app on the console does not have it. The function that reads it is
  replaced whole by `src/input_uwp.c`, which gives the same answer from SDL.
- **The save.** The project opens it next to the program, and on the console that folder is read-only. `src/uwp_entry.cpp` gives it a
  path inside the app's own folder.
- **The frame counter**, `src/contador_fps.h`. It is painted on the game's own image just before showing it, because there is no
  text layer to lean on.

**The alignment of the global arrays**, in 40 definitions across 20 files. This is the one that cost the most. The game asks for some of
its arrays aligned to 4 or to 8 bytes; clang takes a global object of 16 bytes or more as aligned to 16 when its header does not say
otherwise, and writes to it with `movaps`, an instruction that demands it. Whether an array lands on a multiple of 16 is a matter of
luck, and the game closed right after opening with **`0x80000002`, “Data misaligned”**. They now ask for 16. And the attribute moves to
the end of the declaration, after the brackets, because that is the one place where clang and GCC read the same thing.

## What this repository adds

- **`src/uwp_entry.cpp`**, the way in. On the console a program does not start at `main()`: the system creates a window and hands it
  over. SDL does that dance if it is asked to, and this asks it to. It also keeps the save's path, sends what the game says to a file
  —there is no terminal there— and tells SDL to take the **B** button's “back” as handled: the console sends it to the app besides the
  button itself, and closes the app if nobody answers.
- **`src/input_uwp.c`**, the controller, with the same buttons as on the PC and one more: there, the controller's **B** does nothing,
  and here it does the same as **X**.
- **`tools/`** and **`package/`**: the scripts, and one manifest for each game.

## Two things that get in the way when building

**The songs go through GNU's assembler, on purpose.** Each song opens with an alias to a symbol that lives in another file, and
clang's assembler leaves it in a way that the linker rejects: `should not refer to special section 0`. GNU's `as` leaves it as an ordinary
reference, and its objects link with clang's without a complaint: they carry no code, only data.

**clang's headers go before Visual Studio's.** The `emmintrin.h` of Visual C++ only declares its vector instructions, which its
own compiler then resolves; clang's defines them. In the other order, hundreds of symbols have no owner when linking.

## Two games out of one project

They are built from the same tree, with the same scripts, and they have their own objects, program, manifest and save. That is why
`-Juego` is always there.

## How this was verified

On 2026-12-27, steps 2, 3 and 5 of [INSTALL.md](INSTALL.md) were followed from an empty folder, with the commands on that page and in a
window that only knew Windows, Git, Python and Visual Studio. For the two games:

- **Downloading, building, packaging and signing.** 15 minutes in all, on a 24-thread PC. Running `preparar.ps1` again changes
  nothing.
- **The program** has the same size, to the byte, as the one that has been played on the consoles, and its data are identical. Its
  code differs in 139 bytes out of a million, and all of them are addresses: they move because the program keeps the path of the folder
  it was built in.
- **The package** has the same files as that one. The images are the plain ones, and SDL2 is the same version, built with a newer
  Visual C++.

**The packages made that day have not been installed on a console.** The ones that have been played there were built on 2026-10-06
from the same commit.
