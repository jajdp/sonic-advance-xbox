# Building and installing it

*(Español: [INSTALL.es.md](INSTALL.es.md))*

From an empty folder to the game on the console, for *Sonic Advance 2*, *Sonic Advance* or both. Steps 2, 3 and 5 were followed
that way, with the commands on this page, before publishing it. On a 24-thread PC they take about 11 minutes for the first
game and 4 more for the other, and most of that needs nobody in front.

## 1. What the PC needs

| | |
|---|---|
| **Windows** | 10 or 11, 64-bit, and some 3 GB free on the drive you build on |
| **[Git](https://git-scm.com/downloads/win)** | Any recent version |
| **[Python](https://www.python.org/downloads/windows/)** | 3.8 or newer |
| **[Visual Studio 2022](https://visualstudio.microsoft.com/vs/older-downloads/)** | Community is enough, and free. In its installer: the **Desktop development with C++** workload, and under **Individual components**, **Universal Windows Platform tools** (`Microsoft.VisualStudio.ComponentGroup.UWP.Support`), which its search box finds by name |
| **Your own ROM** | For *Sonic Advance 2*, the American version; for *Sonic Advance*, the European one. As a `.gba` file, not inside a `.zip` |

If something is missing, the scripts stop at once and say what.

**Every command on this page goes in the same place:**

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From the folder made for this, `C:\sonic`.

## 2. Download everything

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. These lines make the folder, `C:\sonic`, and go into it.

```powershell
mkdir C:\sonic
cd C:\sonic
git clone https://github.com/jajdp/sonic-advance-xbox
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\preparar.ps1
```

The folder can be another one, as long as its path is short and **has no spaces**.

`preparar.ps1` brings the game's project, the compilers and SDL2, and puts our changes in the project. Nothing of the game itself:
that part is yours. It takes about 3 minutes.

**It worked if** it ends with a green line, `todo listo en C:\sonic`. If it is cut halfway, run it again: what is already there is
left alone.

## 3. Build the game

Put the path of **your** ROM in the line. For *Sonic Advance 2*, about 7 minutes:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\sonic` (type `cd C:\sonic` first).

```powershell
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\compilar.ps1 -Juego sa2 -Rom 'D:\roms\Sonic Advance 2 (USA).gba'
```

And for *Sonic Advance*, some 4 minutes:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\sonic` (type `cd C:\sonic` first).

```powershell
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\compilar.ps1 -Juego sa1 -Rom 'D:\roms\Sonic Advance (Europe).gba'
```

It shows each part as it finishes, and it runs at low priority, so the PC stays usable.

**It worked if** the last line is `listo: C:\sonic\game\build-uwp\sa2\sa2.exe`, or the same with `sa1`. ⚠ That program has the whole
game inside, ROM included: do not share it, nor the package that comes out of step 5.

If it says that yours is not the ROM it needs, it is another version, or a modified one. The ones it takes have these SHA-1:
`7bcd6a07af7c894746fa28073fe0c0e34408022d` for *Sonic Advance 2* and `eb00f101af23d728075ac2117e27ecd8a4b4c3e9` for *Sonic Advance*.

## 4. The certificate

A console only installs signed packages, and the signature is yours. **Once and never again**, create a certificate:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From any folder.

```powershell
New-SelfSignedCertificate -Type Custom -Subject 'CN=My Xbox packages' -FriendlyName 'My Xbox packages' `
    -KeyUsage DigitalSignature -CertStoreLocation 'Cert:\CurrentUser\My' -NotAfter (Get-Date).AddYears(5) `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
```

It stays in your Windows user, and the console does not need a copy.

## 5. The package

For *Sonic Advance 2*; for the other one, with `sa1` instead of `sa2`:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\sonic` (type `cd C:\sonic` first).

```powershell
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\empaquetar.ps1 -Juego sa2 -Version 1.0.0.0
```

**It worked if** it ends with `listo: C:\sonic\paquetes\SonicAdvance2_1.0.0.0_x64.msix`, some 5 MB. Next to it, it leaves
`Microsoft.VCLibs.x64.14.00.appx`, Microsoft's C++ libraries, which the console asks for. If you already had certificates of your
own it stops and lists them: pick one with `-Certificado 'CN=My Xbox packages'`.

The package comes out with plain images: a number on a dark background. To use your own, see [ASSETS.md](ASSETS.md).

## 6. Install it

The console has to be in **Developer Mode** ([how to turn it on](https://learn.microsoft.com/windows/uwp/xbox-apps/devkit-activation)),
**with a profile signed in**, and with its portal enabled: in **Dev Home**, on the **Home** tab, **Remote Access Settings**,
tick **Enable Xbox Device Portal** and set a user name and a password. Dev Home shows the address there.

1. On the PC, open that address in a browser: `https://`, the console's numbers and `:11443` at the end. The browser warns that
   the site is not trusted, because the certificate is the console's own: go on anyway, and type that user name and password.
2. On **Home**, under **My games & apps**, press **Add**.
3. Choose `C:\sonic\paquetes\SonicAdvance2_1.0.0.0_x64.msix` and press **Next**.
4. As a dependency, choose `C:\sonic\paquetes\Microsoft.VCLibs.x64.14.00.appx`, and press **Start**.

**It worked if** **Sonic Advance 2** shows up in that list. There is nothing else to upload: the game travels whole inside the
package. The two games can be installed at the same time, each with its own save.

## 7. Play

| Game Boy Advance | Xbox controller |
|---|---|
| A | **A** |
| B | **X**, and also **B** |
| L and R | **LB** and **RB** |
| Start and Select | **Menu** and **View** |
| D-pad | The D-pad or the left stick |
| (the port's own) Speed up | **RT**, held |
| (the port's own) Frame counter | Click the right stick, **R3**. It starts turned on, at the top right |

⚠ **Going out with the Xbox button closes the game**: that is what Developer Mode does. What the game had already saved is kept;
the level you were in is not.

Two things look wrong and are not your build's fault: garbled tiles at the right of the title in *Sonic Advance 2*, and garbled
backgrounds in the menus of *Sonic Advance*. The PC version has them too; inside the levels they do not happen.

## 8. Update it, or remove it

**A new package**, with new images or because this recipe has changed: `git -C sonic-advance-xbox pull`, then steps 2 (only its
last line), 3 and 5 again, with the version one higher each time — the console refuses a different package with the same number, and
a lower one. Install it on top: the save stays.

**Remove it from the console**: in Dev Home, on the game, the **View** button and **Uninstall**. ⚠ It takes **your save** with it:
it is `LocalState\sa2\sa2\sa2.sav`, or `LocalState\sa2\sa1\sa1.sav` for *Sonic Advance*, and the portal's **File explorer** lets
you download it first.

**From the PC**: delete `C:\sonic`, and the certificate if you do not use it for anything else: in `certmgr.msc`, under
**Personal**, and the copy Windows leaves under **Intermediate Certification Authorities**.

## When it goes wrong

| What you see | What it is |
|---|---|
| `A Visual Studio 2022 le falta: …` | That component is not installed: add it with the Visual Studio Installer |
| `Falta Python 3.8 o más nuevo` | There is no Python, or it is an old one. A new Windows has a `python` that only opens the Store: that is not it |
| `La carpeta … lleva espacios` | The game's project cannot be built from a path with spaces: use another folder, such as `C:\sonic` |
| `preparar-1-juego` or `preparar-4-msys2` fails | There is no connection, or it was cut. Run it again |
| `Esa no es la ROM que hace falta` | It is another version, or a modified one (step 3) |
| The console rejects the package, or installs it and it is still the old one | The version did not go up: step 5 with a higher `-Version` |
| The game is installed, and opening it does nothing | Nobody is signed in on the console: it happens after every restart |

What the game says about itself is in `LocalState\sa2\sa2\registro.txt`, or `LocalState\sa2\sa1\registro.txt`. A normal start
leaves two lines there, and the second one names the controller.
