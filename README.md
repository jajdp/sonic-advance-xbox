# Sonic Advance 2 and Sonic Advance on Xbox — the UWP port

How to take the [sa2](https://github.com/SAT-R/sa2) decompilation of *Sonic Advance 2* and *Sonic Advance* (Game Boy
Advance, 2002 and 2001) and run them **on an Xbox Series X in Developer Mode**, in widescreen and with nothing else to upload: the
game travels whole inside the package you build.

*(Español: [README.es.md](README.es.md))*

It is not a theory: both have been played on two Xbox Series X consoles since 2026-09-16, with a controller.

**To build it and install it: [docs/INSTALL.md](docs/INSTALL.md)**, from an empty folder to the game on the console.

## Which console this was tested on

**An Xbox Series X**, in Developer Mode. Both of the consoles this was built and tested on are Series X,
so that is the only hardware anything claimed here covers.

**A Series S has never been tried — not once.** It is a different machine: less memory available to a
game and a weaker GPU. This may work on one, it may run slower, or it may not start at all; nothing here
has been measured on it. If you run it on a Series S, what you get is not what this README reports, and
none of the numbers here are a promise about that console.

## What is here

| | |
|---|---|
| `tools/` | Three scripts that go from an empty folder to a signed package: they download, build and package, with everything in the exact version this was tested with. And the ones they lean on: the one that puts our changes in the game's project, the one that translates its build to the console's, and the one that draws the plain images |
| `src/` | The way in for the console, the controller and the frame counter |
| `package/` | One manifest for each game. There is nothing to edit in them |
| `docs/` | [The step-by-step](docs/INSTALL.md), [how it works](docs/HOW-IT-WORKS.md), [the exact versions](docs/DEPENDENCIES.md) and [the package's images](docs/ASSETS.md), in English and Spanish |

## What is **not** here

No ROM, no built program, no package, no artwork, no signing certificate, and **not a line of the game's project**: it publishes
no license, so the changes it needs are made by a script that looks for a handful of names. See [`NOTICE.md`](NOTICE.md).

## What you need first

| | |
|---|---|
| A PC | With Windows 10 or 11, Git, Python 3 and Visual Studio 2022. [INSTALL.md](docs/INSTALL.md) says which parts of it |
| Your own ROM | *Sonic Advance 2*, the American version, or *Sonic Advance*, the European one. Or both |
| An Xbox | In Developer Mode |

## What it had to solve

These are the things that cost time. The scripts already deal with all of them:

| | Symptom | Fix |
|---|---|---|
| 1 | It closes right after opening, with `0x80000002`, “Data misaligned” | clang writes to the game's arrays with instructions that want them on a multiple of 16, and the game asks for 4 or 8. 40 definitions now ask for 16 |
| 2 | No controller | The project reads it with XInput, which an app does not have on the console. `src/input_uwp.c` reads it through SDL |
| 3 | It cannot save | The save was opened next to the program, and that folder is read-only there. It goes to the app's own folder |
| 4 | Pressing **B** closes the game | On the console, B is also “back”, and an app that does not answer is closed. `src/uwp_entry.cpp` has SDL answer it |
| 5 | The songs do not link: `should not refer to special section 0` | They go through GNU's assembler instead of clang's |
| 6 | The desktop SDL2 does not load on the console | SDL2's own project for the console is built, from its sources |

[HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) has the detail, and [how it was checked](docs/HOW-IT-WORKS.md#how-this-was-verified).

## Credits and license

**Almost none of what makes this work is ours.** This repository is a recipe that glues together other people's work; without any one of these pieces there would be no port at all.

| What it does | Who made it | License |
|---|---|---|
| **[sa2](https://github.com/SAT-R/sa2)** — the decompilation of *Sonic Advance* and *Sonic Advance 2*, and their PC version | **SAT-R**: freshollie, JaceCear and contributors | none declared |
| **[gpSP](https://github.com/libretro/gpsp)** — inside that project, the code that draws the Game Boy Advance's screen | **Exophase** and **David Guillen Fandos**, adapted by **freshollie** | GPL, version 2 or later |
| **[pokeemerald's PC port](https://github.com/Kurausukun/pokeemerald/tree/pc_port)** — inside that project, the layer that joins the game with SDL, and its sound | **camthesaxman**, **Kurausukun**, **Pidgey** and **NT_x86** | none declared; used there with their permission |
| **[SDL](https://github.com/libsdl-org/SDL)** — window, controller and sound on the console | **Sam Lantinga** and the SDL contributors | zlib |
| **[llvm-mingw](https://github.com/mstorsjo/llvm-mingw)** and **[MSYS2](https://www.msys2.org/)** — the compilers. They are not in the package | **Martin Storsjö**, and the MSYS2 contributors | each piece, its own |

**The entry for the console, the scripts and this documentation** are by **Recompilaciones**, under the [MIT License](LICENSE).

*Sonic Advance* and *Sonic Advance 2* are © SEGA / Sonic Team / Dimps. This project is not affiliated with them, with Microsoft or with
the authors of the projects above, and it distributes nothing that belongs to them — see [`NOTICE.md`](NOTICE.md). Rights holders
can write to **jajdpmail@gmail.com**.
