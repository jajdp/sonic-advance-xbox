# Trae el proyecto del juego y lo que necesita para compilarse, en las versiones con las que está probado, y le pone nuestros
# cambios. Se puede repetir: lo que ya está se queda como está. No baja nada de Sega.
. (Join-Path $PSScriptRoot 'comun.ps1')
if (-not (Get-Command git -EA SilentlyContinue)) { throw 'Falta Git: https://git-scm.com/downloads/win' }
$python = Find-Python
$env:GIT_TERMINAL_PROMPT = '0'             # si una dirección ya no existe, que falle en vez de pedir una contraseña
$descargas = Join-Path $raiz 'descargas'

# Un archivo, comprobado por su SHA-256.
function Get-Archivo([string]$url, [string]$destino, [string]$huella) {
    if (-not (Test-Path -LiteralPath $destino)) {
        New-Item -ItemType Directory -Force (Split-Path -Parent $destino) | Out-Null
        & curl.exe --fail -sSL -o "$destino.parte" $url
        if ($LASTEXITCODE) { throw "No se ha podido bajar $url" }
        Move-Item -LiteralPath "$destino.parte" $destino -Force
    }
    $es = (Get-FileHash -LiteralPath $destino -Algorithm SHA256).Hash
    if ($es -ne $huella) { throw "$destino no es el archivo que se esperaba (SHA-256 $es): apártalo y repite." }
}

# Un .zip, descomprimido en su sitio. $dentro es la carpeta que trae por dentro.
function Get-Carpeta([string]$nombre, [string]$destino, [string]$url, [string]$huella, [string]$dentro) {
    if (Test-Path -LiteralPath $destino) { Write-Host "== $nombre ya estaba" -ForegroundColor Cyan; return }
    Write-Host "== $nombre" -ForegroundColor Cyan
    Get-Archivo $url "$descargas\$nombre.zip" $huella
    New-Item -ItemType Directory -Force "$descargas\$nombre", (Split-Path -Parent $destino) | Out-Null
    & "$env:SystemRoot\System32\tar.exe" -xf "$descargas\$nombre.zip" -C "$descargas\$nombre"
    if ($LASTEXITCODE) { throw "No se ha podido descomprimir $nombre.zip" }
    Move-Item -LiteralPath "$descargas\$nombre\$dentro" $destino
    Write-Host '   bien' -ForegroundColor Green
}

# --- el proyecto del juego -------------------------------------------------------------------------------------------
# Con sus finales de línea tal como los publica: si Git los cambia, «make» no lo entiende.
if (Test-Path -LiteralPath "$arbol\Makefile") { Write-Host '== el juego ya estaba' -ForegroundColor Cyan } else {
    Invoke-Paso 'preparar-1-juego' {
        & git init -q $arbol
        & git -C $arbol config core.autocrlf false
        & git -C $arbol fetch -q --depth 1 'https://github.com/SAT-R/sa2' '393357f7c9d46b5c10b6c41a57b80fe3b58f3c8d'
        if ($LASTEXITCODE -eq 0) { & git -C $arbol -c advice.detachedHead=false checkout -q FETCH_HEAD }
    }
}
Invoke-Paso 'preparar-2-cambios' { & $python -X utf8 (Join-Path $PSScriptRoot 'cambios.py') $arbol }

# --- con qué se compila ----------------------------------------------------------------------------------------------
# La SDL2 de escritorio con la que el proyecto se compila para el PC, en el sitio donde él la busca.
Get-Carpeta 'SDL2-mingw' "$arbol\ext\SDL2-2.30.3" 'https://github.com/libsdl-org/SDL/releases/download/release-2.30.3/SDL2-devel-2.30.3-mingw.zip' `
    'B14845289BAD0B9C7FDDED323ADD7EE10C200EA2219352A4FA7ABA1B0CB7A046' 'SDL2-2.30.3'
# Y las fuentes de la que va en la consola: la compila compilar.ps1.
Get-Carpeta 'SDL2' $sdl2 'https://github.com/libsdl-org/SDL/releases/download/release-2.32.10/SDL2-2.32.10.zip' `
    '12B2DC2EB8F2836100A7916B5D394A0C82F1F7E32693F95F98305403AF242F08' 'SDL2-2.32.10'
Get-Carpeta 'llvm-mingw' $llvm 'https://github.com/mstorsjo/llvm-mingw/releases/download/20260616/llvm-mingw-20260616-ucrt-x86_64.zip' `
    'B9B68A4D276E16FA25802AABA458E4638F64B3884C290AACCDC2D87083B6CA35' 'llvm-mingw-20260616-ucrt-x86_64'

# MSYS2, en esta carpeta y sin tocar el que tengas. Sus paquetes no se pueden fijar: trae los del día.
if (-not (Test-Path -LiteralPath "$msys\usr\bin\bash.exe")) {
    Get-Archivo 'https://github.com/msys2/msys2-installer/releases/download/2026-12-16/msys2-base-x86_64-20261216.sfx.exe' `
        "$descargas\msys2.sfx.exe" 'A05733F07E50A41649316ED7D850F50ECAF1750B2A1BFBA3FD31F9D9DFE41024'
    Invoke-Paso 'preparar-3-msys2' { & "$descargas\msys2.sfx.exe" -y "-o$raiz" }
}
if (-not (Test-Path -LiteralPath "$msys\ucrt64\bin\g++.exe")) {
    # La primera vez se prepara a sí mismo; y se pone al día en dos veces, porque a la primera cambia el programa que lo hace.
    Invoke-Paso 'preparar-4-msys2' {
        Invoke-Msys 'true'
        Invoke-Msys 'pacman --noconfirm --noprogressbar -Syuu'
        Invoke-Msys 'pacman --noconfirm --noprogressbar -Syuu'
        Invoke-Msys ('pacman --noconfirm --noprogressbar -S --needed make mingw-w64-ucrt-x86_64-gcc ' +
            'mingw-w64-ucrt-x86_64-libpng mingw-w64-ucrt-x86_64-pkgconf')
    }
}
Write-Host "todo listo en $raiz. La carpeta «descargas» ya no hace falta." -ForegroundColor Green
