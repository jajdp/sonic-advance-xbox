# Lo que comparten los demás guiones: las rutas, Visual Studio, MSYS2 y cómo se cuenta cada paso. No se ejecuta solo.
#
# Todo va en una misma carpeta, la que contiene a este repositorio:
#
#   <raíz>\sonic-advance-xbox\   este repositorio
#   <raíz>\game\                 el proyecto del juego (SAT-R/sa2), con nuestros cambios   \
#   <raíz>\msys64\               un MSYS2 aparte, con GCC: hace los datos del juego         |  los trae
#   <raíz>\llvm-mingw\           clang: compila el juego para la consola                    |  preparar.ps1
#   <raíz>\SDL2\                 SDL2, que aquí se compila para la consola                 /
#   <raíz>\paquetes\             lo que se instala en la consola: lo deja empaquetar.ps1
#   <raíz>\registros\            todo lo que dice cada paso
$ErrorActionPreference = 'Stop'
(Get-Process -Id $PID).PriorityClass = 'BelowNormal'       # compila con todos los núcleos sin estorbar a lo demás

$repo      = Split-Path -Parent $PSScriptRoot
$raiz      = Split-Path -Parent $repo
$arbol     = Join-Path $raiz 'game'
$msys      = Join-Path $raiz 'msys64'
$llvm      = Join-Path $raiz 'llvm-mingw'
$sdl2      = Join-Path $raiz 'SDL2'
$sdl2Bin   = Join-Path $sdl2 'VisualC-WinRT\x64\Release\SDL-UWP'
$paquetes  = Join-Path $raiz 'paquetes'
$registros = Join-Path $raiz 'registros'
if ($raiz -match '\s') { throw "La carpeta «$raiz» lleva espacios, y el proyecto del juego no los admite: usa otra, como C:\sonic." }

# Los dos juegos salen del mismo proyecto. «rom» es el nombre con el que busca la tuya, y «sha1», el archivo que dice cuál es.
$juegos = @{
    sa2 = @{ nombre = 'Sonic Advance 2'; rom = 'sa2.gba';         sha1 = 'sa2.sha1'; version = 'la americana (USA)' }
    sa1 = @{ nombre = 'Sonic Advance';   rom = 'baserom_sa1.gba'; sha1 = 'sa1.sha1'; version = 'la europea (Europe)' }
}

function Confirm-Ruta([string]$ruta, [string]$que) {
    if (-not (Test-Path -LiteralPath $ruta)) { throw "No está $ruta`n   $que" }
}

# Trae a esta sesión el entorno «store» de Visual Studio 2022: las cabeceras y las bibliotecas que la consola admite.
function Import-VisualStudio {
    $vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
    Confirm-Ruta $vswhere 'Falta Visual Studio 2022.'
    $piezas = [ordered]@{
        'Microsoft.VisualStudio.Component.VC.Tools.x86.x64' = 'Desktop development with C++'
        'Microsoft.VisualStudio.ComponentGroup.UWP.Support' = 'Universal Windows Platform tools'
    }
    $vs = & $vswhere -latest -products '*' -version '[17.0,18.0)' -requires @($piezas.Keys) -property installationPath
    if (-not $vs) {
        $faltan = @($piezas.Keys | Where-Object { -not (& $vswhere -products '*' -version '[17.0,18.0)' -requires $_ -property installationPath) })
        throw 'A Visual Studio 2022 le falta: ' + (@($faltan | ForEach-Object { "«$($piezas[$_])»" }) -join ', ') + '. Se añade con su instalador.'
    }
    $bat = Join-Path $vs 'VC\Auxiliary\Build\vcvarsall.bat'
    & cmd.exe /c "`"$bat`" x64 store >nul 2>&1 && set" | ForEach-Object {
        if ($_ -match '^([^=]+)=(.*)$') { Set-Item -Path "Env:$($Matches[1])" -Value $Matches[2] -EA SilentlyContinue }
    }
    if ($env:VSCMD_ARG_app_plat -ne 'UWP') { throw 'vcvarsall.bat x64 store no ha dejado su entorno.' }
}

# Una orden en el MSYS2 de esta carpeta. Desde la carpeta en la que se esté.
function Invoke-Msys([string]$orden) {
    $env:MSYSTEM = 'UCRT64'
    $env:CHERE_INVOKING = '1'
    & "$msys\usr\bin\bash.exe" -lc $orden
}

# Python 3, sea por su lanzador («py») o por su nombre. El «python» de un Windows sin Python solo abre la Tienda: ese no vale.
function Find-Python {
    $ErrorActionPreference = 'SilentlyContinue'
    foreach ($orden in @('py', '-3'), @('python'), @('python3')) {
        if (-not (Get-Command $orden[0])) { continue }
        $opciones = @($orden | Select-Object -Skip 1)
        $ruta = & $orden[0] @opciones -c 'import sys; print(sys.executable if sys.version_info >= (3, 8) else 0)' 2>$null
        if ($ruta -and (Test-Path -LiteralPath $ruta)) { return $ruta }
    }
    throw 'Falta Python 3.8 o más nuevo: https://www.python.org/downloads/windows/'
}

# Ejecuta un paso guardando todo lo que dice en registros\<nombre>.log. Si falla, enseña lo que importa y se detiene.
# Sus variables empiezan todas por «paso»: la orden que recibe ve las de esta función antes que las de su propio guion.
function Invoke-Paso([string]$pasoNombre, [scriptblock]$pasoOrden) {
    New-Item -ItemType Directory -Force $registros | Out-Null
    $pasoRegistro = Join-Path $registros "$pasoNombre.log"
    Write-Host "== $pasoNombre" -ForegroundColor Cyan
    $pasoReloj = [Diagnostics.Stopwatch]::StartNew()
    $pasoAntes = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'     # para la PowerShell de Windows, un simple aviso por stderr es un error
    $global:LASTEXITCODE = 0
    $pasoSalida = New-Object IO.StreamWriter($pasoRegistro, $false, (New-Object Text.UTF8Encoding $false))
    try {
        & $pasoOrden *>&1 | ForEach-Object { $pasoSalida.WriteLine("$_") }
        $pasoCodigo = $LASTEXITCODE
    } finally { $pasoSalida.Close(); $ErrorActionPreference = $pasoAntes }
    if ($pasoCodigo) {
        $pasoMalas = @(Select-String -LiteralPath $pasoRegistro -Pattern '\berror\b|undefined symbol|fatal:' | Select-Object -First 8)
        if ($pasoMalas) { $pasoMalas | ForEach-Object { Write-Host "   $($_.Line)" } }
        else { Get-Content -LiteralPath $pasoRegistro -Tail 12 | ForEach-Object { Write-Host "   $_" } }
        throw "$pasoNombre ha fallado (código $pasoCodigo). Entero, en $pasoRegistro"
    }
    Write-Host ('   bien, {0:N0} s' -f $pasoReloj.Elapsed.TotalSeconds) -ForegroundColor Green
}
