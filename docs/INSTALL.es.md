# Compilarlo e instalarlo

*(English: [INSTALL.md](INSTALL.md))*

De una carpeta vacía al juego en la consola, para *Sonic Advance 2*, *Sonic Advance* o los dos. Los pasos 2, 3 y 5 se siguieron
así, con las órdenes de esta página, antes de publicarla. En un PC de 24 hilos tardan unos 11 minutos con el primer juego y 4 más
con el otro, y casi todo ese rato no hace falta estar delante.

## 1. Lo que necesita el PC

| | |
|---|---|
| **Windows** | 10 u 11, de 64 bits, y unos 3 GB libres en la unidad donde se compila |
| **[Git](https://git-scm.com/downloads/win)** | Cualquier versión reciente |
| **[Python](https://www.python.org/downloads/windows/)** | 3.8 o más nuevo |
| **[Visual Studio 2022](https://visualstudio.microsoft.com/vs/older-downloads/)** | Basta el Community, que es gratis. En su instalador: la carga de trabajo **Desarrollo para el escritorio con C++** (*Desktop development with C++*) y, en **Componentes individuales**, **Universal Windows Platform tools** (`Microsoft.VisualStudio.ComponentGroup.UWP.Support`), que su buscador encuentra por el nombre |
| **Tu propia ROM** | De *Sonic Advance 2*, la versión americana; de *Sonic Advance*, la europea. Como archivo `.gba`, no dentro de un `.zip` |

Si falta algo, los guiones se paran enseguida y dicen qué.

**Todas las órdenes de esta página van en el mismo sitio:**

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde la carpeta que se crea para esto, `C:\sonic`.

## 2. Bajarlo todo

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Estas líneas crean la carpeta, `C:\sonic`, y entran en ella.

```powershell
mkdir C:\sonic
cd C:\sonic
git clone https://github.com/jajdp/sonic-advance-xbox
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\preparar.ps1
```

La carpeta puede ser otra, siempre que su ruta sea corta y **no lleve espacios**.

`preparar.ps1` trae el proyecto del juego, los compiladores y SDL2, y pone nuestros cambios en el proyecto. Nada del juego en sí:
esa parte es tuya. Tarda unos 3 minutos.

**Ha ido bien si** termina con una línea verde, `todo listo en C:\sonic`. Si se corta a medias, vuelve a ejecutarlo: lo que ya está
se queda como está.

## 3. Compilar el juego

Pon en la línea la ruta de **tu** ROM. Para *Sonic Advance 2*, unos 7 minutos:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\sonic` (escribe antes `cd C:\sonic`).

```powershell
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\compilar.ps1 -Juego sa2 -Rom 'D:\roms\Sonic Advance 2 (USA).gba'
```

Y para *Sonic Advance*, unos 4 minutos:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\sonic` (escribe antes `cd C:\sonic`).

```powershell
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\compilar.ps1 -Juego sa1 -Rom 'D:\roms\Sonic Advance (Europe).gba'
```

Enseña cada parte según termina, y va con prioridad baja, así que el PC se puede seguir usando.

**Ha ido bien si** la última línea es `listo: C:\sonic\game\build-uwp\sa2\sa2.exe`, o la misma con `sa1`. ⚠ Ese programa lleva el
juego entero dentro, con lo de tu ROM: no lo compartas, ni tampoco el paquete que sale del paso 5.

Si dice que la tuya no es la ROM que hace falta, es de otra versión, o está modificada. Las que acepta tienen estos SHA-1:
`7bcd6a07af7c894746fa28073fe0c0e34408022d` la de *Sonic Advance 2* y `eb00f101af23d728075ac2117e27ecd8a4b4c3e9` la de *Sonic Advance*.

## 4. El certificado

Una consola solo instala paquetes firmados, y la firma es tuya. **Una vez y nunca más**, crea un certificado:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde cualquier carpeta.

```powershell
New-SelfSignedCertificate -Type Custom -Subject 'CN=My Xbox packages' -FriendlyName 'My Xbox packages' `
    -KeyUsage DigitalSignature -CertStoreLocation 'Cert:\CurrentUser\My' -NotAfter (Get-Date).AddYears(5) `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
```

Se queda en tu usuario de Windows, y la consola no necesita una copia.

## 5. El paquete

Para *Sonic Advance 2*; para el otro, con `sa1` en vez de `sa2`:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\sonic` (escribe antes `cd C:\sonic`).

```powershell
powershell -ExecutionPolicy Bypass -File sonic-advance-xbox\tools\empaquetar.ps1 -Juego sa2 -Version 1.0.0.0
```

**Ha ido bien si** termina con `listo: C:\sonic\paquetes\SonicAdvance2_1.0.0.0_x64.msix`, de unos 5 MB. Al lado deja
`Microsoft.VCLibs.x64.14.00.appx`, las bibliotecas de C++ de Microsoft, que la consola pide. Si ya tenías otros certificados tuyos,
se para y los enumera: elige uno con `-Certificado 'CN=My Xbox packages'`.

El paquete sale con unas imágenes sencillas: un número sobre un fondo oscuro. Para poner las tuyas, mira [ASSETS.es.md](ASSETS.es.md).

## 6. Instalarlo

La consola tiene que estar en **modo desarrollador** ([cómo se activa](https://learn.microsoft.com/es-es/windows/uwp/xbox-apps/devkit-activation)),
**con un perfil iniciado** y con su portal encendido: en **Dev Home**, pestaña **Home**, **Remote Access Settings**, marca
**Enable Xbox Device Portal** y pon un usuario y una contraseña. La dirección la enseña ahí el propio Dev Home.

1. En el PC, abre esa dirección en un navegador: `https://`, los números de la consola y `:11443` al final. El navegador avisa de
   que el sitio no es de confianza, porque el certificado es de la propia consola: sigue adelante y escribe ese usuario y esa
   contraseña.
2. En **Home**, dentro de **My games & apps**, pulsa **Add**.
3. Elige `C:\sonic\paquetes\SonicAdvance2_1.0.0.0_x64.msix` y pulsa **Next**.
4. Como dependencia, elige `C:\sonic\paquetes\Microsoft.VCLibs.x64.14.00.appx`, y pulsa **Start**.

**Ha ido bien si** **Sonic Advance 2** aparece en esa lista. No hay que subir nada más: el juego viaja entero dentro del paquete.
Los dos juegos pueden estar instalados a la vez, cada uno con su partida.

## 7. Jugar

| Game Boy Advance | Mando de Xbox |
|---|---|
| A | **A** |
| B | **X**, y también **B** |
| L y R | **LB** y **RB** |
| Start y Select | **Menú** y **Ver** |
| Cruceta | La cruceta o la palanca izquierda |
| (propio del port) Acelerar | **RT**, sin soltarlo |
| (propio del port) Contador de fotogramas | Pulsar la palanca derecha, **R3**. Empieza encendido, arriba a la derecha |

⚠ **Salir con el botón Xbox cierra el juego**: es lo que hace el modo desarrollador. Lo que el juego ya había guardado se queda; el
nivel en el que estabas, no.

Dos cosas se ven mal y no son culpa de tu compilación: unos cuadros revueltos a la derecha del título en *Sonic Advance 2*, y los
fondos revueltos en los menús de *Sonic Advance*. La versión de PC también los tiene; dentro de los niveles no pasa.

## 8. Actualizarlo o quitarlo

**Un paquete nuevo**, con otras imágenes o porque esta receta ha cambiado: `git -C sonic-advance-xbox pull`, y después otra vez los
pasos 2 (solo su última línea), 3 y 5, subiendo la versión cada vez: la consola no admite un paquete distinto con el mismo número,
ni uno más bajo. Se instala encima: la partida se queda.

**Quitarlo de la consola**: en Dev Home, sobre el juego, el botón **Ver** y **Uninstall**. ⚠ Se lleva **tu partida**: es
`LocalState\sa2\sa2\sa2.sav`, o `LocalState\sa2\sa1\sa1.sav` la de *Sonic Advance*, y el **File explorer** del portal deja bajarla
antes.

**Del PC**: borra `C:\sonic`, y el certificado si no lo usas para nada más: en `certmgr.msc`, dentro de **Personal**, y la copia que
Windows deja en **Entidades de certificación intermedias**.

## Cuando algo sale mal

| Lo que ves | Lo que es |
|---|---|
| `A Visual Studio 2022 le falta: …` | Ese componente no está instalado: añádelo con el instalador de Visual Studio |
| `Falta Python 3.8 o más nuevo` | No hay Python, o es viejo. Un Windows nuevo trae un `python` que solo abre la Tienda: ese no vale |
| `La carpeta … lleva espacios` | El proyecto del juego no se puede compilar desde una ruta con espacios: usa otra carpeta, como `C:\sonic` |
| Falla `preparar-1-juego` o `preparar-4-msys2` | No hay conexión, o se ha cortado. Vuelve a ejecutarlo |
| `Esa no es la ROM que hace falta` | Es de otra versión, o está modificada (paso 3) |
| La consola rechaza el paquete, o lo instala y sigue siendo el de antes | La versión no ha subido: el paso 5 con un `-Version` más alto |
| El juego está instalado, y al abrirlo no hace nada | No hay ningún perfil iniciado en la consola: pasa después de cada reinicio |

Lo que el juego cuenta de sí mismo está en `LocalState\sa2\sa2\registro.txt`, o en `LocalState\sa2\sa1\registro.txt`. Un arranque
normal deja ahí dos líneas, y la segunda nombra el mando.
