"""Arma PDF Studio para compartir: PyInstaller en modo carpeta («onedir»), la autoprueba del
.exe y un ZIP con el instalador para el usuario actual (sin permisos de administrador).

Uso (con el .venv):
    .\\.venv\\Scripts\\python.exe -m pip install -r requirements-empaquetado.txt
    .\\.venv\\Scripts\\python.exe -m pdf_studio.dependencias.programas   # Tesseract y Ghostscript → programas\\
    .\\.venv\\Scripts\\python.exe herramientas\\empaquetar.py            # arma, prueba y comprime
    .\\.venv\\Scripts\\python.exe herramientas\\empaquetar.py --sin-zip  # solo la carpeta
    ... empaquetar.py --sin-ventana          # sin abrir la ventana del .exe (servidores de CI)
    ... empaquetar.py --zip-desde CARPETA    # solo el ZIP de una carpeta ya armada (p. ej. firmada)
    ... empaquetar.py --setup-desde CARPETA  # PDFStudio-<versión>-Setup.exe (Inno Setup 6) de esa carpeta
    ... empaquetar.py --copias-fijas         # copias sin versión y SHA256SUMS.txt de todo lo publicado

Los releases oficiales los arma GitHub Actions (.github/workflows/release.yml); con
SOURCE_DATE_EPOCH el ZIP es reproducible. También se escribe dist\\SHA256SUMS.txt.

Resultado:
    dist\\PDF Studio\\PDFStudio\\PDFStudio.exe   (la aplicación)
    dist\\PDF Studio\\PDFStudio\\tesseract\\     (Tesseract incluido, con español e inglés)
    dist\\PDF Studio\\PDFStudio\\ghostscript\\   (Ghostscript incluido)
    dist\\PDF Studio\\Instalar.cmd               (copia a %LOCALAPPDATA%\\Programs y crea accesos directos)
    dist\\PDFStudio-<versión>-windows.zip        (todo lo anterior, para compartir)
    dist\\PDFStudio-<versión>-Setup.exe          (instalador de un solo archivo, con --setup-desde)
    dist\\PDFStudio-Setup.exe y PDFStudio-windows.zip   (copias sin versión, con --copias-fijas: los
                                                links «releases/latest/download/...» bajan la última)
"""
from __future__ import annotations

import hashlib
import importlib.metadata as metadata
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from pdf_studio import NOMBRE_APP, __version__  # noqa: E402

DIST = RAIZ / "dist"
BUILD = RAIZ / "build"
SALIDA = DIST / NOMBRE_APP                 # carpeta que va en el ZIP
NOMBRE_EXE = "PDFStudio"

# Lo que la app no usa: achica el paquete (QtWebEngine solo pesa más de 100 MB)
EXCLUIR = ["tkinter", "pytest", "_pytest", "pytestqt", "pymupdf4llm", "pymupdf_layout", "onnxruntime",
           "PyInstaller", "setuptools", "pip",
           "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
           "PySide6.QtWebChannel", "PySide6.QtWebSockets", "PySide6.QtQuick", "PySide6.QtQml",
           "PySide6.QtQuickWidgets", "PySide6.Qt3DCore", "PySide6.Qt3DRender", "PySide6.QtMultimedia",
           "PySide6.QtMultimediaWidgets", "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtPdf",
           "PySide6.QtPdfWidgets", "PySide6.QtSql", "PySide6.QtTest",
           "PySide6.QtBluetooth", "PySide6.QtPositioning", "PySide6.QtSensors", "PySide6.QtSerialPort",
           "PySide6.QtDesigner", "PySide6.QtHelp", "PySide6.QtOpenGL", "PySide6.QtOpenGLWidgets"]

# Paquetes que se importan tarde (dentro de funciones) o cargan módulos por nombre
SUBMODULOS = ["pdf_studio", "pyhanko", "pyhanko_certvalidator", "spylls", "ocrmypdf", "pikepdf"]
DATOS = ["docx", "ocrmypdf", "pyhanko", "pypdfium2_raw", "pypdfium2"]
METADATOS = ["ocrmypdf", "pikepdf", "pyhanko", "pymupdf", "pypdfium2", "img2pdf", "pdfminer.six"]


# Lo que PyInstaller trae arrastrado por plugins de Qt que la app no usa (teclado virtual →
# Quick/Qml/OpenGL; imágenes PDF de Qt → QtPdf), el video de OpenCV y el OpenGL por software.
# Se borra después de armar; la autoprueba y la prueba de la ventana lo validan. QtNetwork sí
# va: la instancia única (pdf_studio/instancia.py) usa su canal local.
PODAR = ["cv2/opencv_videoio_ffmpeg*.dll", "PySide6/opengl32sw.dll",
         "PySide6/plugins/platforminputcontexts/qtvirtualkeyboardplugin.dll", "PySide6/Qt6VirtualKeyboard.dll",
         "PySide6/Qt6Quick.dll", "PySide6/Qt6Qml*.dll", "PySide6/Qt6OpenGL.dll",
         "PySide6/plugins/imageformats/qpdf.dll", "PySide6/Qt6Pdf.dll",
         "PySide6/plugins/generic/qtuiotouchplugin.dll"]
TRADUCCIONES = ("_es.qm", "_en.qm")       # de las de Qt, solo español e inglés

def programas_incluidos() -> Path:
    """Carpeta con Tesseract y Ghostscript ya armados y verificados (ver dependencias/programas.py)."""
    from pdf_studio.dependencias import programas
    base = programas.carpeta_del_repo()
    for p in programas.PROGRAMAS:
        if not programas.esta_completo(base / p.clave, p):
            raise SystemExit(f"Falta {p.titulo} en {base / p.clave}. Armalo con:\n"
                             f"  python -m pdf_studio.dependencias.programas")
    return base


def copiar_programas(carpeta: Path, base: Path | None = None) -> None:
    """Copia Tesseract y Ghostscript al lado del .exe y verifica que no les falte ninguna DLL."""
    from pdf_studio.dependencias import programas
    base = base or programas_incluidos()
    for p in programas.PROGRAMAS:
        destino = carpeta / p.clave
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(base / p.clave, destino)
        archivos = [n for n in (p.ejecutable, "gsdll64.dll") if (destino / n).is_file()]
        _usados, faltan = programas.dependencias(destino, archivos)
        if faltan:
            raise SystemExit(f"A {p.titulo} le faltan bibliotecas: {', '.join(sorted(faltan))}")


def podar(carpeta: Path) -> int:
    interna = carpeta / "_internal"
    borrados = 0
    for patron in PODAR:
        for ruta in interna.glob(patron):
            borrados += ruta.stat().st_size
            ruta.unlink()
    for ruta in (interna / "PySide6" / "translations").glob("*.qm"):
        if not ruta.name.endswith(TRADUCCIONES):
            borrados += ruta.stat().st_size
            ruta.unlink()
    return borrados


def _argumentos() -> list[str]:
    sep = ";"
    args = ["--noconfirm", "--clean", "--name", NOMBRE_EXE, "--windowed",
            "--icon", str(RAIZ / "pdf_studio" / "recursos" / "logo.ico"),
            "--distpath", str(SALIDA), "--workpath", str(BUILD), "--specpath", str(BUILD),
            "--paths", str(RAIZ),
            "--add-data", f"{RAIZ / 'pdf_studio' / 'recursos'}{sep}pdf_studio/recursos",
            "--add-data", f"{RAIZ / 'pdf_studio' / 'dependencias' / 'datos'}{sep}pdf_studio/dependencias/datos"]
    for m in SUBMODULOS:
        args += ["--collect-submodules", m]
    for d in DATOS:
        args += ["--collect-data", d]
    for m in METADATOS:
        try:
            metadata.version(m)
            args += ["--copy-metadata", m]
        except metadata.PackageNotFoundError:
            pass
    for m in EXCLUIR:
        args += ["--exclude-module", m]
    args.append(str(RAIZ / "pdf_studio" / "app.py"))
    return args


def licencias_de_terceros() -> str:
    """Lista de los paquetes incluidos y sus licencias (para LICENCIAS-TERCEROS.txt)."""
    lineas = [f"{NOMBRE_APP} {__version__} se distribuye bajo la licencia AGPL-3.0 (ver LICENSE.txt).",
              "Incluye estos componentes de terceros, cada uno con su licencia:", ""]
    # Los paquetes cuyos módulos están todos excluidos no van en el .exe (pymupdf trae también
    # pymupdf4llm, que se excluye, pero pymupdf sí va)
    modulos_de: dict[str, set[str]] = {}
    for modulo, dists in metadata.packages_distributions().items():
        if not modulo.startswith("_"):
            for d in dists:
                modulos_de.setdefault(d.lower(), set()).add(modulo)
    excluidos = {m for m in EXCLUIR if "." not in m}
    vistos = {d for d, modulos in modulos_de.items() if modulos and modulos <= excluidos}
    for dist in sorted(metadata.distributions(), key=lambda d: (d.metadata["Name"] or "").lower()):
        nombre = dist.metadata["Name"]
        if not nombre or nombre.lower() in vistos or nombre.lower() in {
                "pyinstaller", "pyinstaller-hooks-contrib", "pytest", "pytest-qt", "pip", "setuptools", "altgraph",
                "pefile", "pywin32-ctypes", "iniconfig"}:
            continue
        vistos.add(nombre.lower())
        licencia = dist.metadata.get("License-Expression") or dist.metadata.get("License") or ""
        if not licencia or len(licencia) > 80 or licencia.upper() == "UNKNOWN":
            clasificadores = [c.split("::")[-1].strip() for c in (dist.metadata.get_all("Classifier") or [])
                              if c.startswith("License ::")]
            licencia = ", ".join(clasificadores) or licencia[:80] or "ver el paquete"
        lineas.append(f"- {nombre} {dist.version}: {licencia}")
    lineas += ["", "Recursos incluidos:",
               "- Íconos Lucide (ISC): pdf_studio/recursos/iconos/LICENSE-lucide.txt",
               "- Fuentes Liberation (SIL OFL 1.1), Carlito y Caladea (SIL OFL 1.1): pdf_studio/recursos/fuentes",
               "- Diccionarios es_AR (RLA-ES: GPL-3.0 / LGPL-3.0 / MPL-1.1) y en_US (SCOWL: MIT y BSD): "
               "pdf_studio/recursos/diccionarios",
               ""]
    return "\n".join(lineas + programas_de_terceros()) + "\n"


def programas_de_terceros(base: Path | None = None) -> list[str]:
    """Sección de Tesseract y Ghostscript (en las carpetas tesseract y ghostscript, junto al .exe),
    con el texto completo de cada licencia al final."""
    from pdf_studio.dependencias import programas as pr
    base = base or pr.carpeta_del_repo()
    etiqueta_gs = pr.INSTALADOR_GHOSTSCRIPT.url.rsplit("/", 2)[-2]
    textos: dict[str, tuple[str, list[str]]] = {}      # sha256 → (texto, de qué es)

    def texto(ruta: Path, de: str) -> None:
        if not ruta.is_file():
            raise SystemExit(f"Falta el texto de licencia {ruta}: armá de nuevo los programas.")
        datos = ruta.read_bytes()
        clave = hashlib.sha256(datos).hexdigest()
        textos.setdefault(clave, (datos.decode("utf-8", "replace"), []))[1].append(de)

    lineas = ["Programas incluidos (se ejecutan aparte; versión fija, descargados de su fuente oficial y "
              "verificados con SHA-256):",
              f"- Tesseract OCR {pr.TESSERACT_VERSION}: Apache-2.0. Texto: PDFStudio/tesseract/LICENSE-tesseract.txt. "
              f"Fuente: https://github.com/tesseract-ocr/tesseract/tree/{pr.TESSERACT_VERSION}",
              f"  Instalador: {pr.INSTALADOR_TESSERACT.url} (SHA-256 {pr.INSTALADOR_TESSERACT.sha256})",
              f"- Modelos de idioma {pr.TESSDATA_VERSION} (spa, eng): Apache-2.0. Texto: "
              "PDFStudio/tesseract/LICENSE-tessdata_best.txt. Fuente: https://github.com/tesseract-ocr/tessdata_best",
              "- Bibliotecas que trae el instalador oficial de Tesseract para Windows (PDFStudio/tesseract/*.dll). "
              "Cada texto es del proyecto y la etiqueta indicados, bajado de su repositorio o sitio oficial:"]
    carpeta_t, carpeta_g = base / "tesseract", base / "ghostscript"
    if not carpeta_t.is_dir() or not carpeta_g.is_dir():
        raise SystemExit("Faltan los programas armados: python -m pdf_studio.dependencias.programas")
    texto(carpeta_t / "LICENSE-tesseract.txt", f"Tesseract OCR {pr.TESSERACT_VERSION}")
    texto(carpeta_t / "LICENSE-tessdata_best.txt", pr.TESSDATA_VERSION)
    for nombre_prog, carpeta in (("tesseract", carpeta_t), ("ghostscript", carpeta_g)):
        for dll, lic in pr.licencias_de(carpeta):
            rutas = [f"PDFStudio/{nombre_prog}/licencias/{lic.carpeta}/{t.destino}" for t in lic.textos]
            if nombre_prog == "tesseract":
                lineas.append(f"    {dll}: {lic.proyecto}, {lic.spdx}. Texto: {', '.join(rutas)}")
            for t in lic.textos:
                texto(carpeta / "licencias" / lic.carpeta / t.destino, f"{lic.proyecto} ({t.destino})")
    texto(carpeta_g / "COPYING-ghostscript.txt", f"Ghostscript {pr.GHOSTSCRIPT_VERSION}")
    lineas += [f"- Ghostscript {pr.GHOSTSCRIPT_VERSION} (Artifex Software): AGPL-3.0. "
               "Texto: PDFStudio/ghostscript/COPYING-ghostscript.txt. "
               f"Fuente: https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/tag/{etiqueta_gs}",
               f"  Instalador: {pr.INSTALADOR_GHOSTSCRIPT.url} (SHA-256 {pr.INSTALADOR_GHOSTSCRIPT.sha256})",
               "- Runtime de Microsoft Visual C++ (" + ", ".join(pr.RUNTIME_MSVC) + ") en PDFStudio/ghostscript, "
               f"los mismos que trae PySide6: {pr.LICENCIA_MSVC.spdx}. Texto: "
               f"PDFStudio/ghostscript/licencias/{pr.LICENCIA_MSVC.carpeta}/crtlicense.txt",
               "", "Tesseract y Ghostscript se usan siempre desde estas carpetas: no se instala nada en Windows.",
               "", "=" * 78, "TEXTOS COMPLETOS DE LAS LICENCIAS DE LOS PROGRAMAS INCLUIDOS", "=" * 78]
    for _clave, (contenido, de) in textos.items():
        lineas += ["", "-" * 78, "Para: " + "; ".join(de), "-" * 78, "", contenido.rstrip()]
    return lineas


def armar() -> Path:
    import PyInstaller.__main__
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    PyInstaller.__main__.run(_argumentos())
    carpeta = SALIDA / NOMBRE_EXE
    exe = carpeta / f"{NOMBRE_EXE}.exe"
    if not exe.is_file():
        raise SystemExit("PyInstaller no generó el .exe")
    print(f"Podado: {podar(carpeta) / 1024 / 1024:.0f} MB que la app no usa")
    copiar_programas(carpeta)
    instalador = RAIZ / "instalador"
    for archivo in ("instalar.ps1", "desinstalar.ps1", "Instalar.cmd"):
        shutil.copy2(instalador / archivo, SALIDA / archivo)
    shutil.copy2(RAIZ / "LICENSE", SALIDA / "LICENSE.txt")
    shutil.copy2(RAIZ / "README.md", SALIDA / "LEEME.md")
    (SALIDA / "LICENCIAS-TERCEROS.txt").write_text(licencias_de_terceros(), encoding="utf-8")
    (SALIDA / "VERSION.txt").write_text(__version__ + "\n", encoding="utf-8")
    return exe


def autoprueba(exe: Path) -> bool:
    resultado = BUILD / "autoprueba.json"
    resultado.unlink(missing_ok=True)
    r = subprocess.run([str(exe), "--autoprueba", str(resultado)], timeout=600)
    datos = json.loads(resultado.read_text(encoding="utf-8")) if resultado.exists() else {}
    for nombre, estado in datos.items():
        print(f"  {nombre:24} {estado}")
    ok = r.returncode == 0 and bool(datos) and all(v == "ok" or v.startswith("omitida") for v in datos.values())
    print("Autoprueba del .exe:", "OK" if ok else f"FALLÓ (código {r.returncode})")
    return ok


def prueba_ventana(exe: Path, segundos: float = 12.0) -> bool:
    """Abre el .exe de verdad (con la ventana y el plugin de Windows de Qt) con un PDF de
    ejemplo: tiene que seguir abierto pasados unos segundos (si le falta algo, se cierra)."""
    import time

    import pymupdf
    pdf = BUILD / "ventana_prueba.pdf"
    with pymupdf.open() as doc:
        doc.new_page().insert_text((72, 100), "Prueba de la ventana de PDF Studio", fontsize=14)
        doc.save(pdf)
    proceso = subprocess.Popen([str(exe), str(pdf)])
    try:
        time.sleep(segundos)
        sigue = proceso.poll() is None
    finally:
        proceso.terminate()
        try:
            proceso.wait(timeout=20)
        except subprocess.TimeoutExpired:
            proceso.kill()
    print("Prueba de la ventana:", "OK" if sigue else f"FALLÓ (se cerró con código {proceso.returncode})")
    return sigue


def comprimir(carpeta: Path = SALIDA) -> Path:
    """ZIP reproducible: orden fijo, rutas con «/» y fecha fija (SOURCE_DATE_EPOCH, la del
    commit en GitHub Actions; si no está, la de los archivos)."""
    import os
    import time
    destino = DIST / nombre_zip()
    destino.unlink(missing_ok=True)
    epoca = os.environ.get("SOURCE_DATE_EPOCH")
    fecha = time.gmtime(max(int(epoca), 315532800))[:6] if epoca else None      # el ZIP no admite antes de 1980
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for ruta in sorted(carpeta.rglob("*"), key=lambda p: p.relative_to(carpeta).as_posix()):
            if not ruta.is_file():
                continue
            nombre = (Path(NOMBRE_APP) / ruta.relative_to(carpeta)).as_posix()
            if fecha is None:
                z.write(ruta, nombre)
                continue
            info = zipfile.ZipInfo(nombre, date_time=fecha)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, ruta.read_bytes(), compresslevel=6)
    return destino


def tamano(carpeta: Path) -> str:
    total = sum(p.stat().st_size for p in carpeta.rglob("*") if p.is_file())
    return f"{total / 1024 / 1024:.0f} MB"


def sumas_sha256(*archivos: Path) -> Path:
    """SHA256SUMS.txt al lado de los archivos (formato de sha256sum)."""
    import hashlib
    destino = DIST / "SHA256SUMS.txt"
    lineas = [f"{hashlib.sha256(a.read_bytes()).hexdigest()}  {a.name}" for a in archivos]
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return destino


INNO = RAIZ / "instalador" / "PDFStudio.iss"
SETUP_FIJO = "PDFStudio-Setup.exe"
ZIP_FIJO = "PDFStudio-windows.zip"


def nombre_setup(version: str = __version__) -> str:
    return f"PDFStudio-{version}-Setup.exe"


def nombre_zip(version: str = __version__) -> str:
    return f"PDFStudio-{version}-windows.zip"


def buscar_iscc() -> Path:
    """El compilador de Inno Setup 6: la variable ISCC o donde lo deja su instalador."""
    import os
    candidatos = [os.environ.get("ISCC", "")]
    for variable, sub in (("ProgramFiles(x86)", "Inno Setup 6"), ("ProgramFiles", "Inno Setup 6"),
                          ("LOCALAPPDATA", "Programs/Inno Setup 6")):
        if os.environ.get(variable):
            candidatos.append(str(Path(os.environ[variable]) / sub / "ISCC.exe"))
    for c in candidatos:
        if c and Path(c).is_file():
            return Path(c)
    raise SystemExit("No se encontró Inno Setup 6 (ISCC.exe). Indicá su ruta en la variable ISCC.")


def imagenes_setup(destino: Path = BUILD) -> tuple[list[Path], list[Path]]:
    """Imágenes del asistente con el logo (BMP, que Inno Setup acepta siempre), en tamaño normal
    y doble para pantallas con escala. Colores de la paleta clara de la app."""
    from PIL import Image

    from pdf_studio.config import DIR_RECURSOS
    from pdf_studio.ui.tema import CLARO
    destino.mkdir(parents=True, exist_ok=True)
    logo = Image.open(DIR_RECURSOS / "logo_256.png").convert("RGBA")

    def imagen(ancho: int, alto: int, lado: int, color: str, nombre: str) -> Path:
        fondo = Image.new("RGBA", (ancho, alto), color)
        chico = logo.resize((lado, lado), Image.Resampling.LANCZOS)
        fondo.alpha_composite(chico, ((ancho - lado) // 2, (alto - lado) // 2))
        ruta = destino / nombre
        fondo.convert("RGB").save(ruta, format="BMP")
        return ruta
    grandes = [imagen(164 * k, 314 * k, 112 * k, CLARO.superficie, f"setup_grande_{k}x.bmp") for k in (1, 2)]
    chicas = [imagen(55 * k, 55 * k, 48 * k, CLARO.fondo, f"setup_chica_{k}x.bmp") for k in (1, 2)]
    return grandes, chicas


def comprobar_carpeta(carpeta: Path) -> None:
    """La carpeta del ZIP tiene que estar completa: el Setup lleva exactamente lo mismo."""
    app = carpeta / NOMBRE_EXE
    for necesario in (app / f"{NOMBRE_EXE}.exe", app / "tesseract" / "tesseract.exe",
                      app / "tesseract" / "tessdata" / "spa.traineddata",
                      app / "tesseract" / "tessdata" / "eng.traineddata", app / "ghostscript" / "gswin64c.exe",
                      carpeta / "LICENSE.txt", carpeta / "LICENCIAS-TERCEROS.txt", carpeta / "LEEME.md",
                      carpeta / "VERSION.txt"):
        if not necesario.is_file():
            raise SystemExit(f"Falta {necesario}: armá primero la carpeta (herramientas/empaquetar.py).")
    version = (carpeta / "VERSION.txt").read_text(encoding="utf-8").strip()
    if version != __version__:
        raise SystemExit(f"La carpeta es de la versión {version} y el código de la {__version__}.")


def argumentos_iscc(carpeta: Path, grandes: list[Path], chicas: list[Path]) -> list[str]:
    return [str(buscar_iscc()), "/Qp", f"/DVersion={__version__}", f"/DOrigen={carpeta}",
            f"/DSalida={DIST.resolve()}", f"/DNombreSalida={Path(nombre_setup()).stem}",
            "/DImagenGrande=" + ",".join(str(g) for g in grandes),
            "/DImagenChica=" + ",".join(str(c) for c in chicas), str(INNO)]


def armar_setup(carpeta: Path) -> Path:
    """Instalador de un solo archivo con el mismo contenido que el ZIP (la app, Tesseract con
    español e inglés y Ghostscript). `carpeta` es la que va en el ZIP (dist/PDF Studio o la firmada)."""
    carpeta = carpeta.resolve()
    comprobar_carpeta(carpeta)
    grandes, chicas = imagenes_setup()
    DIST.mkdir(parents=True, exist_ok=True)
    destino = DIST / nombre_setup()
    destino.unlink(missing_ok=True)
    subprocess.run(argumentos_iscc(carpeta, grandes, chicas), check=True)
    if not destino.is_file():
        raise SystemExit("Inno Setup no generó el instalador")
    return destino


def copias_fijas() -> Path:
    """Copias con nombre sin versión, para los links fijos
    (https://github.com/demian-luda/pdf-studio/releases/latest/download/PDFStudio-Setup.exe),
    y SHA256SUMS.txt de todo lo que se publica."""
    publicar = []
    for versionado, fijo in ((nombre_setup(), SETUP_FIJO), (nombre_zip(), ZIP_FIJO)):
        origen = DIST / versionado
        if not origen.is_file():
            raise SystemExit(f"Falta {origen}")
        shutil.copy2(origen, DIST / fijo)
        publicar += [origen, DIST / fijo]
    return sumas_sha256(*publicar)


def main(argv: list[str]) -> int:
    if "--setup-desde" in argv:
        setup = armar_setup(Path(argv[argv.index("--setup-desde") + 1]))
        print(f"Instalador: {setup} ({setup.stat().st_size / 1024 / 1024:.1f} MB)")
        return 0
    if "--copias-fijas" in argv:
        print(copias_fijas().read_text(encoding="utf-8"))
        return 0
    if "--zip-desde" in argv:
        # Solo comprimir una carpeta ya armada (p. ej. la que devuelve SignPath con el .exe firmado)
        carpeta = Path(argv[argv.index("--zip-desde") + 1])
        zip_ = comprimir(carpeta)
        print(f"ZIP: {zip_} ({zip_.stat().st_size / 1024 / 1024:.1f} MB, {zip_.stat().st_size} bytes)\n"
              f"{sumas_sha256(zip_).read_text(encoding='utf-8')}")
        return 0
    programas_incluidos()            # antes de armar: si faltan, se avisa enseguida
    exe = armar()
    print(f"Listo: {exe} ({tamano(SALIDA)})")
    if "--sin-prueba" not in argv and not autoprueba(exe):
        return 1
    if "--sin-prueba" not in argv and "--sin-ventana" not in argv and not prueba_ventana(exe):
        return 1
    if "--sin-zip" not in argv:
        zip_ = comprimir()
        sumas_sha256(zip_)
        print(f"ZIP para compartir: {zip_} ({zip_.stat().st_size / 1024 / 1024:.0f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
