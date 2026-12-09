# Prueba de punta a punta del instalador de un solo archivo (PDFStudio-<versión>-Setup.exe).
# La corre GitHub Actions (.github/workflows/release.yml) en una máquina limpia; NO correrla en
# una PC de uso diario: instala y desinstala PDF Studio de verdad para el usuario actual.
#
#   1. (con -CarpetaZip) instala antes con el ZIP (instalar.ps1), como alguien que ya lo tenía;
#   2. instala el Setup en modo silencioso y revisa archivos, accesos directos y registro;
#   3. corre la autoprueba sobre la app INSTALADA (OCR real con Tesseract, compresión con Ghostscript…);
#   4. vuelve a instalar encima (actualización) y comprueba que se conservan los datos del usuario;
#   5. desinstala en modo silencioso y comprueba que no queden restos, salvo los datos del usuario.
#
# Uso: pwsh -File herramientas/probar_setup.ps1 -Setup dist/PDFStudio-0.5.0-Setup.exe -Version 0.5.0 `
#        [-CarpetaZip "dist/PDF Studio"] [-Registros build/setup]
param(
    [Parameter(Mandatory = $true)][string]$Setup,
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$CarpetaZip = "",
    [string]$Registros = "build/setup"
)

$ErrorActionPreference = "Stop"
$Setup = (Resolve-Path $Setup).Path
New-Item -ItemType Directory -Force $Registros | Out-Null
$Registros = (Resolve-Path $Registros).Path

$app = Join-Path $env:LOCALAPPDATA "Programs\PDF Studio"
$exe = Join-Path $app "PDFStudio.exe"
$local = Join-Path $env:LOCALAPPDATA "PDFStudio"
$desinstalar = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall"
$claveSetup = "$desinstalar\{87131D3D-77BA-4A70-9E06-256BC9AB0EE5}_is1"
$claveZip = "$desinstalar\PDFStudio"
$abrirCon = "HKCU:\Software\Classes\Applications\PDFStudio.exe"
$listaAbrirCon = "HKCU:\Software\Classes\.pdf\OpenWithList\PDFStudio.exe"
$accesos = (Join-Path ([Environment]::GetFolderPath("Programs")) "PDF Studio.lnk"),
           (Join-Path ([Environment]::GetFolderPath("Desktop")) "PDF Studio.lnk")
# Datos del usuario que tienen que sobrevivir a la actualización y a la desinstalación
$firma = Join-Path $env:APPDATA "PDFStudio\firmas\prueba-setup.png"
$preferencias = "HKCU:\Software\PDFStudio\PDF Studio"

$fallas = 0
function Comprobar([bool]$condicion, [string]$que) {
    if ($condicion) { Write-Host "  ok     $que" }
    else { Write-Host "  FALLA  $que" -ForegroundColor Red; $script:fallas++ }
}

function Instalar([string]$nombre) {
    $log = Join-Path $Registros "$nombre.log"
    $p = Start-Process -FilePath $Setup -Wait -PassThru -ArgumentList @(
        "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-", "/LOG=`"$log`"")
    Comprobar ($p.ExitCode -eq 0) "el Setup terminó bien ($nombre, código $($p.ExitCode))"
}

function Comprobar-Instalada {
    Comprobar (Test-Path $exe) "PDFStudio.exe en $app"
    foreach ($archivo in "tesseract\tesseract.exe", "tesseract\tessdata\spa.traineddata",
                         "tesseract\tessdata\eng.traineddata", "ghostscript\gswin64c.exe", "_internal",
                         "LICENSE.txt", "LICENCIAS-TERCEROS.txt", "VERSION.txt", "unins000.exe") {
        Comprobar (Test-Path (Join-Path $app $archivo)) "incluye $archivo"
    }
    Comprobar (-not (Test-Path (Join-Path $app "desinstalar.ps1"))) "sin restos del instalador del ZIP"
    foreach ($acceso in $accesos) { Comprobar (Test-Path $acceso) "acceso directo $acceso" }
    Comprobar (Test-Path $claveSetup) "aparece en Configuración → Aplicaciones"
    if (Test-Path $claveSetup) {
        $datos = Get-ItemProperty $claveSetup
        Comprobar ($datos.DisplayName -eq "PDF Studio") "nombre en Aplicaciones: $($datos.DisplayName)"
        Comprobar ($datos.DisplayVersion -eq $Version) "versión en Aplicaciones: $($datos.DisplayVersion)"
        Comprobar ($datos.InstallLocation.TrimEnd("\") -eq $app) "carpeta: $($datos.InstallLocation)"
    }
    Comprobar (-not (Test-Path $claveZip)) "una sola entrada en Aplicaciones (no la del ZIP)"
    $comando = (Get-ItemProperty "$abrirCon\shell\open\command" -ErrorAction SilentlyContinue).'(default)'
    Comprobar ($comando -eq "`"$exe`" `"%1`"") "«Abrir con» para los PDF: $comando"
    Comprobar (Test-Path $listaAbrirCon) "PDF Studio en la lista «Abrir con» de .pdf"
    Comprobar (-not (Test-Path "HKCU:\Software\Classes\.pdf\shell")) "no cambia el programa predeterminado"
}

Write-Host "== Estado inicial"
if (Test-Path $app) { throw "Ya hay una instalación en $($app): esta prueba es para una máquina limpia." }

if ($CarpetaZip) {
    Write-Host "== Instalación anterior con el ZIP (instalar.ps1)"
    $r = Start-Process -FilePath "powershell.exe" -Wait -PassThru -NoNewWindow -ArgumentList @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $CarpetaZip 'instalar.ps1')`"")
    Comprobar ($r.ExitCode -eq 0) "instalar.ps1 terminó bien"
    Comprobar (Test-Path $claveZip) "el ZIP dejó su entrada en Aplicaciones"
}

# Datos del usuario de antes (firmas en %APPDATA%, preferencias en el registro)
New-Item -ItemType Directory -Force (Split-Path $firma) | Out-Null
[IO.File]::WriteAllBytes($firma, [byte[]](137, 80, 78, 71, 13, 10, 26, 10))
New-Item -Force $preferencias | Out-Null
Set-ItemProperty -Path $preferencias -Name "prueba_setup" -Value "conservar"

Write-Host "== Instalación con el Setup (silenciosa)"
Instalar "instalar"
Comprobar-Instalada

Write-Host "== Autoprueba de la app instalada (OCR real, Ghostscript, firma, Word…)"
$resultado = Join-Path $Registros "autoprueba.json"
$p = Start-Process -FilePath $exe -Wait -PassThru -ArgumentList @("--autoprueba", "`"$resultado`"")
Comprobar ($p.ExitCode -eq 0) "la autoprueba terminó bien (código $($p.ExitCode))"
if (Test-Path $resultado) {
    $pruebas = Get-Content $resultado -Raw -Encoding utf8 | ConvertFrom-Json
    foreach ($prueba in $pruebas.PSObject.Properties) {
        # En la app instalada nada se puede omitir: Tesseract y Ghostscript vienen incluidos
        Comprobar ($prueba.Value -eq "ok") ("{0,-24} {1}" -f $prueba.Name, $prueba.Value)
    }
    foreach ($necesaria in "OCR con Tesseract", "Ghostscript") {
        Comprobar ($null -ne $pruebas.$necesaria) "la autoprueba incluye «$necesaria»"
    }
} else {
    Comprobar $false "la autoprueba escribió su resultado"
}

Write-Host "== Actualización: instalar de nuevo encima"
Instalar "actualizar"
Comprobar-Instalada
Comprobar (Test-Path $firma) "la firma guardada sigue en %APPDATA%\PDFStudio"
Comprobar ((Get-ItemProperty $preferencias -ErrorAction SilentlyContinue).prueba_setup -eq "conservar") "las preferencias siguen"

Write-Host "== Desinstalación (silenciosa)"
Comprobar (Test-Path $local) "la app usó %LOCALAPPDATA%\PDFStudio (caché), que se tiene que borrar"
$desinstalador = Join-Path $app "unins000.exe"
$p = Start-Process -FilePath $desinstalador -Wait -PassThru -ArgumentList @(
    "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/LOG=`"$(Join-Path $Registros 'desinstalar.log')`"")
Comprobar ($p.ExitCode -eq 0) "el desinstalador terminó bien (código $($p.ExitCode))"
# El desinstalador se copia a %TEMP% y sigue desde ahí: se espera a que termine
$limite = (Get-Date).AddMinutes(3)
while ((Get-Date) -lt $limite -and ((Test-Path $app) -or (Test-Path $claveSetup))) { Start-Sleep -Seconds 2 }

Write-Host "== Sin restos"
Comprobar (-not (Test-Path $app)) "se borró la carpeta $app"
foreach ($acceso in $accesos) { Comprobar (-not (Test-Path $acceso)) "se borró $acceso" }
foreach ($clave in $claveSetup, $claveZip, $abrirCon, $listaAbrirCon) {
    Comprobar (-not (Test-Path $clave)) "se borró $clave"
}
Comprobar (-not (Test-Path $local)) "se borró %LOCALAPPDATA%\PDFStudio (caché)"
Comprobar (-not (Get-Process -Name PDFStudio -ErrorAction SilentlyContinue)) "no quedó PDF Studio abierto"
Comprobar (Test-Path $firma) "los datos del usuario quedan (%APPDATA%\PDFStudio)"
Comprobar ((Get-ItemProperty $preferencias -ErrorAction SilentlyContinue).prueba_setup -eq "conservar") "las preferencias quedan"

# Limpieza de los datos de prueba
Remove-Item -Force $firma -ErrorAction SilentlyContinue
Remove-ItemProperty -Path $preferencias -Name "prueba_setup" -ErrorAction SilentlyContinue

if ($fallas -gt 0) {
    Write-Host "La prueba del Setup tuvo $fallas falla(s)." -ForegroundColor Red
    exit 1
}
Write-Host "La prueba del Setup pasó completa." -ForegroundColor Green
