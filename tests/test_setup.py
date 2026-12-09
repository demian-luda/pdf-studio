"""Instalador de un solo archivo (Inno Setup): que use la misma carpeta, accesos directos y claves
que el instalador del ZIP, que no pida administrador, que lleve lo mismo que el ZIP, que el
workflow lo arme, lo pruebe instalado y lo publique con nombre fijo, y que la firma quede preparada.
Son pruebas estáticas y livianas: el Setup de verdad se arma, instala y desinstala en GitHub
Actions (herramientas/probar_setup.ps1)."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
INSTALADOR = RAIZ / "instalador"
ISS = INSTALADOR / "PDFStudio.iss"
WORKFLOW = RAIZ / ".github" / "workflows" / "release.yml"
APP_ID = "{87131D3D-77BA-4A70-9E06-256BC9AB0EE5}"
sys.path.insert(0, str(RAIZ / "herramientas"))


def _iss() -> str:
    return ISS.read_text(encoding="utf-8-sig")


def _seccion(texto: str, nombre: str) -> str:
    m = re.search(rf"^\[{nombre}\]\s*$(.*?)(?=^\[|\Z)", texto, re.M | re.S)
    assert m, f"falta la sección [{nombre}]"
    return m.group(1)


def test_setup_por_usuario_sin_administrador():
    setup = _seccion(_iss(), "Setup")
    assert re.search(r"^PrivilegesRequired=lowest$", setup, re.M)
    assert re.search(r"^PrivilegesRequiredOverridesAllowed=$", setup, re.M)    # no ofrece elevar
    assert "{localappdata}" in setup and "{pf}" not in setup and "{commonpf" not in setup
    assert "HKLM" not in _iss()


def test_misma_carpeta_accesos_y_claves_que_el_instalador_del_zip():
    texto = _iss()
    instalar = (INSTALADOR / "instalar.ps1").read_text(encoding="utf-8-sig")
    assert r"DefaultDirName={localappdata}\Programs\PDF Studio" in texto
    assert r'Join-Path $env:LOCALAPPDATA "Programs\PDF Studio"' in instalar
    iconos = _seccion(texto, "Icons")
    assert r'Name: "{userprograms}\PDF Studio"' in iconos and r'Name: "{userdesktop}\PDF Studio"' in iconos
    assert '"PDF Studio.lnk"' in instalar
    registro = _seccion(texto, "Registry")
    for clave in (r"Software\Classes\Applications\PDFStudio.exe", r"Software\Classes\.pdf\OpenWithList\PDFStudio.exe"):
        assert clave in registro
        assert clave.removeprefix("Software") in instalar
    # Nunca cambia el programa predeterminado
    assert r"Classes\.pdf\shell" not in texto and "UserChoice" not in texto
    # Reemplaza la entrada de «Aplicaciones» del instalador del ZIP (y viceversa)
    assert re.search(r"Uninstall\\PDFStudio\"; Flags: deletekey dontcreatekey", registro)
    for script in ("instalar.ps1", "desinstalar.ps1"):
        assert f"Uninstall\\{APP_ID}_is1" in (INSTALADOR / script).read_text(encoding="utf-8-sig")
    assert re.search(r"^AppId=\{" + re.escape(APP_ID) + "$", texto, re.M)


def test_lleva_lo_mismo_que_el_zip_y_reemplaza_la_version_anterior():
    texto = _iss()
    archivos = _seccion(texto, "Files")
    assert r'Source: "{#Origen}\PDFStudio\*"' in archivos and "recursesubdirs" in archivos
    for extra in ("LICENSE.txt", "LICENCIAS-TERCEROS.txt", "LEEME.md", "VERSION.txt"):
        assert extra in archivos
    borrar = _seccion(texto, "InstallDelete")
    for carpeta in ("_internal", "tesseract", "ghostscript"):
        assert rf'"{{app}}\{carpeta}"' in borrar
    assert "desinstalar.ps1" in borrar


def test_desinstalar_deja_los_datos_del_usuario():
    borrar = _seccion(_iss(), "UninstallDelete")
    assert r'"{localappdata}\PDFStudio"' in borrar and '"{app}"' in borrar
    assert "{userappdata}" not in borrar and "{appdata}" not in borrar.lower().replace("{localappdata}", "")


ISL = INSTALADOR / "Rioplatense.isl"


def _mensajes_isl(seccion: str) -> dict[str, str]:
    texto = ISL.read_text(encoding="utf-8-sig")
    return dict(re.findall(r"^([A-Za-z0-9]+)=(.*)$", _seccion(texto, seccion), re.M))


def test_todos_los_textos_del_instalador_en_rioplatense():
    """El .iss usa su propio archivo de idioma, con TODAS las claves de Default.isl de Inno
    Setup (tests/claves_inno_isl.txt), así ningún texto por defecto queda con «usted»."""
    texto = _iss()
    assert re.search(r'^Name: "es"; MessagesFile: "Rioplatense.isl"$', _seccion(texto, "Languages"), re.M)
    assert "compiler:Languages" not in texto and not re.search(r"^\[Messages\]", texto, re.M)
    assert ISL.read_bytes().startswith(b"\xef\xbb\xbf")
    claves = (RAIZ / "tests" / "claves_inno_isl.txt").read_text(encoding="utf-8").split()
    mensajes, propios = _mensajes_isl("Messages"), _mensajes_isl("CustomMessages")
    for clave in claves:
        if clave.startswith("custom:"):
            assert clave.removeprefix("custom:") in propios, clave
        else:
            assert clave in mensajes, clave
    for clave in ("WelcomeLabel2", "FinishedLabel", "SetupAppRunningError", "ConfirmUninstall", "ClickNext"):
        assert mensajes[clave], clave
    assert mensajes["ClickNext"].startswith("Hacé clic en «Siguiente»")
    usted = re.compile(r"haga clic|por favor|\bdesea|\bsu\b|\bsus\b|\bud\b|seleccione|introduzca|"
                       r"debe iniciar|espere|está seguro|ciérrelo|presione|inténtelo", re.I)
    for clave, valor in {**mensajes, **propios}.items():
        assert not usted.search(valor), f"{clave}: {valor}"
    # Los marcadores (%1, [name]...) son los mismos que en el original: Inno los reemplaza
    assert "%1" in mensajes["SetupWindowTitle"] and "[name/ver]" in mensajes["WelcomeLabel2"]


def test_textos_en_espanol_icono_y_abrir_al_terminar():
    texto = _iss()
    assert r"SetupIconFile=..\pdf_studio\recursos\logo.ico" in texto
    assert (RAIZ / "pdf_studio" / "recursos" / "logo.ico").is_file()
    run = _seccion(texto, "Run")
    assert "PDFStudio.exe" in run and "postinstall" in run and "skipifsilent" in run and "Abrir PDF Studio" in run
    assert "(beta)" in texto


def test_pide_cerrar_la_app_abierta():
    """El Setup busca el mutex que crea la app al abrirse."""
    from pdf_studio.instancia import MUTEX_APP_ABIERTA
    assert f'#define MutexApp "{MUTEX_APP_ABIERTA}"' in _iss()
    assert "AppMutex={#MutexApp}" in _iss()
    assert "marcar_app_abierta()" in (RAIZ / "pdf_studio" / "app.py").read_text(encoding="utf-8")


def test_iss_en_utf8_con_bom():
    """Inno Setup 6 lee el script como UTF-8 solo si tiene BOM; si no, las tildes salen mal."""
    assert ISS.read_bytes().startswith(b"\xef\xbb\xbf")


def test_argumentos_de_iscc(tmp_path, monkeypatch):
    empaquetar = pytest.importorskip("empaquetar")
    monkeypatch.setenv("ISCC", str(tmp_path / "ISCC.exe"))
    (tmp_path / "ISCC.exe").write_bytes(b"MZ")
    from pdf_studio import __version__
    args = empaquetar.argumentos_iscc(tmp_path / "PDF Studio", [tmp_path / "g.bmp"], [tmp_path / "c.bmp"])
    assert args[0] == str(tmp_path / "ISCC.exe") and args[-1] == str(ISS)
    assert f"/DVersion={__version__}" in args
    assert f"/DNombreSalida=PDFStudio-{__version__}-Setup" in args
    assert f"/DOrigen={tmp_path / 'PDF Studio'}" in args


def test_imagenes_del_asistente(tmp_path):
    empaquetar = pytest.importorskip("empaquetar")
    from PIL import Image
    grandes, chicas = empaquetar.imagenes_setup(tmp_path)
    assert [Image.open(g).size for g in grandes] == [(164, 314), (328, 628)]
    assert [Image.open(c).size for c in chicas] == [(55, 55), (110, 110)]
    assert all(Image.open(r).format == "BMP" for r in grandes + chicas)


def test_setup_exige_la_carpeta_completa(tmp_path):
    empaquetar = pytest.importorskip("empaquetar")
    (tmp_path / "PDFStudio").mkdir()
    (tmp_path / "PDFStudio" / "PDFStudio.exe").write_bytes(b"MZ")
    with pytest.raises(SystemExit, match="tesseract"):
        empaquetar.comprobar_carpeta(tmp_path)


def test_copias_con_nombre_fijo_y_sumas(tmp_path, monkeypatch):
    import hashlib
    empaquetar = pytest.importorskip("empaquetar")
    monkeypatch.setattr(empaquetar, "DIST", tmp_path)
    (tmp_path / empaquetar.nombre_setup()).write_bytes(b"MZ setup")
    (tmp_path / empaquetar.nombre_zip()).write_bytes(b"PK zip")
    sumas = empaquetar.copias_fijas().read_text(encoding="utf-8").splitlines()
    assert (tmp_path / "PDFStudio-Setup.exe").read_bytes() == b"MZ setup"
    assert (tmp_path / "PDFStudio-windows.zip").read_bytes() == b"PK zip"
    nombres = [linea.split("  ", 1)[1] for linea in sumas]
    assert sorted(nombres) == sorted([empaquetar.nombre_setup(), "PDFStudio-Setup.exe",
                                      empaquetar.nombre_zip(), "PDFStudio-windows.zip"])
    assert sumas[0].split()[0] == hashlib.sha256(b"MZ setup").hexdigest()


def test_workflow_arma_prueba_y_publica_el_setup():
    texto = WORKFLOW.read_text(encoding="utf-8")
    # Inno Setup con versión, URL oficial y SHA-256 fijos, verificado antes de ejecutarlo
    assert re.search(r'INNO_URL: "https://github\.com/jrsoftware/issrc/releases/download/[^"]+\.exe"', texto)
    assert re.search(r'INNO_SHA256: "[0-9a-f]{64}"', texto)
    inno = texto[texto.index("- name: Inno Setup"):texto.index("- name: Armar PDFStudio-Setup.exe")]
    assert inno.index("Get-FileHash") < inno.index("Get-AuthenticodeSignature") < inno.index("Start-Process")
    # El Setup sale de la misma carpeta que el ZIP (la firmada, si la firma está activa)
    assert "--setup-desde $env:CARPETA_APP" in texto and "--zip-desde $env:CARPETA_APP" in texto
    # Se prueba instalado: después de firmarlo y antes de publicar
    prueba = texto.index("herramientas/probar_setup.ps1")
    assert texto.index("Firmar el Setup con SignPath") < prueba < texto.index("Publicar el release")
    assert "-CarpetaZip $env:CARPETA_APP" in texto
    # Se publica con versión y con nombre fijo, sin marcarlo como pre-release
    publicar = texto[texto.index("- name: Publicar el release"):]
    for nombre in ("PDFStudio-$version-Setup.exe", "PDFStudio-Setup.exe", "PDFStudio-$version-windows.zip",
                   "PDFStudio-windows.zip", "SHA256SUMS.txt"):
        assert nombre in publicar, nombre
    assert "--prerelease" not in publicar and "--latest" in publicar
    assert "--copias-fijas" in texto


def test_firma_del_setup_preparada_y_desactivada():
    texto = WORKFLOW.read_text(encoding="utf-8")
    firma = texto[texto.index("Firmar el Setup con SignPath"):texto.index("Comprobar la firma del Setup")]
    assert "if: ${{ vars.SIGNPATH_HABILITADO == 'true' }}" in firma
    assert "vars.SIGNPATH_SETUP_ARTIFACT_CONFIGURATION_SLUG" in firma
    assert "steps.setup-sin-firmar.outputs.artifact-id" in firma
    configuracion = (RAIZ / ".signpath" / "artifact-configuration-setup.xml").read_text(encoding="utf-8")
    assert '<pe-file path="PDFStudio-*-Setup.exe">' in configuracion and "<authenticode-sign />" in configuracion
    politica = (RAIZ / "CODE_SIGNING.md").read_text(encoding="utf-8")
    assert "SIGNPATH_SETUP_ARTIFACT_CONFIGURATION_SLUG" in politica and "Setup.exe" in politica
    assert "artifact-configuration-setup.xml" in politica


def test_readme_con_links_fijos_y_beta():
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    setup = "https://github.com/demian-luda/pdf-studio/releases/latest/download/PDFStudio-Setup.exe"
    zip_ = "https://github.com/demian-luda/pdf-studio/releases/latest/download/PDFStudio-windows.zip"
    assert setup in readme and zip_ in readme
    assert readme.index(setup) < readme.index(zip_)          # el Setup primero: es el recomendado
    assert "Beta" in readme and "https://github.com/demian-luda/pdf-studio/issues" in readme


@pytest.mark.parametrize("nombre", ["probar_setup.ps1"])
def test_prueba_del_setup_con_bom_y_sin_errores_de_sintaxis(nombre):
    ruta = RAIZ / "herramientas" / nombre
    datos = ruta.read_bytes()
    assert datos.startswith(b"\xef\xbb\xbf")
    texto = datos.decode("utf-8-sig")
    assert "unins000.exe" in texto and "--autoprueba" in texto and "/VERYSILENT" in texto
    assert f"{APP_ID}_is1" in texto
    if shutil.which("powershell") is None:
        pytest.skip("sin PowerShell")
    comando = ("$e = $null; [System.Management.Automation.Language.Parser]::ParseFile("
               f"'{ruta}', [ref]$null, [ref]$e) | Out-Null; $e.Count")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", comando], capture_output=True, text=True,
                       timeout=60)
    assert r.stdout.strip() == "0", r.stdout + r.stderr
