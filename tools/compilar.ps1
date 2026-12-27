# Compila uno de los dos juegos para la consola: game\build-uwp\<juego>\<juego>.exe
#   compilar.ps1 -Juego sa2 -Rom 'D:\roms\Sonic Advance 2 (USA).gba'
#   compilar.ps1 -Juego sa1 -Rom 'D:\roms\Sonic Advance (Europe).gba'
#
# La ROM solo hace falta la primera vez: se copia al proyecto con el nombre que él espera, y el juego se lleva dentro lo que
# saca de ella. Si se corta, se repite y sigue por donde iba.
param(
    [Parameter(Mandatory)][ValidateSet('sa2', 'sa1')][string]$Juego,
    [string]$Rom
)
. (Join-Path $PSScriptRoot 'comun.ps1')
Confirm-Ruta "$arbol\Makefile" 'Falta el proyecto del juego: ejecuta preparar.ps1.'
Confirm-Ruta "$msys\ucrt64\bin\g++.exe" 'Falta el compilador de MSYS2: ejecuta preparar.ps1.'
Confirm-Ruta "$llvm\bin\clang.exe" 'Falta clang: ejecuta preparar.ps1.'
$python = Find-Python
$este = $juegos[$Juego]

# --- la ROM ----------------------------------------------------------------------------------------------------------
$suya = Join-Path $arbol $este.rom
$buena = (Get-Content -LiteralPath (Join-Path $arbol $este.sha1) -Raw).Trim().Split(' ')[0]
if (-not $Rom) {
    if (-not (Test-Path -LiteralPath $suya)) { throw "Falta tu ROM de $($este.nombre), $($este.version): dila con -Rom." }
    $Rom = $suya
}
Confirm-Ruta $Rom 'Es la ruta que has escrito para tu ROM.'
$huella = (Get-FileHash -LiteralPath $Rom -Algorithm SHA1).Hash
if ($huella -ne $buena) { throw "Esa no es la ROM que hace falta, $($este.version): su SHA-1 es $huella y tendría que ser $buena" }
if (-not (Test-Path -LiteralPath $suya)) { Copy-Item -LiteralPath $Rom $suya }

# --- el juego para el PC, que es de donde salen los datos ------------------------------------------------------------
# Con más de ocho a la vez, la generación de los datos de Sonic Advance ha llegado a fallar.
$hilos = [Math]::Min(8, [Environment]::ProcessorCount)
Push-Location $arbol
try {
    Invoke-Paso "compilar-$Juego-1-pc" {
        Invoke-Msys "make tools && make -j$hilos sdl_win32 GAME_NAME=$Juego PREFIX="
    }
    # Lo que «make» haría si cambiara un archivo: de ahí se leen las opciones de compilación y la lista de lo que lleva el juego.
    Invoke-Paso "compilar-$Juego-2-ordenes" {
        Invoke-Msys "make -n -W src/core.c PLATFORM=sdl_win32 CPU_ARCH=i386 GAME_NAME=$Juego PREFIX="
    }
} finally { Pop-Location }

# --- para la consola -------------------------------------------------------------------------------------------------
Import-VisualStudio
if (-not (Test-Path -LiteralPath "$sdl2Bin\SDL2.dll")) {
    Invoke-Paso 'compilar-sdl2' {
        & msbuild "$sdl2\VisualC-WinRT\SDL-UWP.vcxproj" /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v143 `
            "/p:WindowsTargetPlatformVersion=$($env:WindowsSDKVersion.TrimEnd('\'))" /m /nologo /verbosity:minimal
    }
}
New-Item -ItemType Directory -Force "$arbol\uwp" | Out-Null
Copy-Item -Path "$repo\src\*" -Destination "$arbol\uwp" -Force
Invoke-Paso "compilar-$Juego-3-consola" {
    & $python -X utf8 (Join-Path $PSScriptRoot 'construir_uwp.py') --juego $Juego --arbol $arbol --llvm $llvm --msys $msys `
        --sdl2 $sdl2 --ordenes (Join-Path $registros "compilar-$Juego-2-ordenes.log")
}
$exe = Join-Path $arbol "build-uwp\$Juego\$Juego.exe"
Confirm-Ruta $exe 'La compilación no ha dejado el programa.'
Write-Host ('listo: {0}  ({1:N1} MB)' -f $exe, ((Get-Item -LiteralPath $exe).Length / 1MB)) -ForegroundColor Green
