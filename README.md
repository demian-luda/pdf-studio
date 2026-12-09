# PDF Studio

Editor de PDF para Windows, **libre y gratuito** (licencia AGPL-3.0). Todo se hace en tu
computadora: los documentos no se suben a ningún lado.

> **Beta.** PDF Studio ya se puede usar todos los días, pero puede tener errores. Si encontrás uno,
> [reportalo en GitHub](https://github.com/demian-luda/pdf-studio/issues) (Issues): contá qué hiciste
> y qué pasó.

**[⬇ Descargar PDF Studio para Windows](https://github.com/demian-luda/pdf-studio/releases/latest/download/PDFStudio-Setup.exe)**
(instalador de un solo archivo, siempre la última versión)

![PDF Studio](docs/capturas/claro_principal.png)

## Qué hace

- **Ver y buscar**: zoom, miniaturas, búsqueda, resaltado y notas. Tema claro, oscuro o según Windows.
- **Varios PDFs en pestañas**: con PDF Studio abierto, un doble clic en otro PDF lo suma como pestaña en la misma ventana. Cada PDF se vuelve a abrir en la página y el zoom donde lo dejaste.
- **Editar y mover texto** con la misma fuente. Solo cambia lo que editaste: el resto de la línea conserva sus códigos, su fuente y su posición. Si la fuente embebida está recortada, se usa la del sistema, incluidas las fuentes variables; si no está, se ofrece instalarla o reemplazarla.
- **Caracteres sin glifo** (los rectángulos de muchas listas exportadas desde Word): se conservan tal cual, o se reemplazan o quitan en todo el documento, con vista previa.
- **Reemplazar una fuente en todo el documento** (modo armónico): se priorizan las métricamente compatibles, así no se corren las líneas.
- **Firmas en imagen**: una biblioteca de firmas con «Quitar fondo».
- **Firma digital con certificado** (.pfx / .p12), visible o invisible, y **validación** de las firmas de un PDF. Incluye un certificado de prueba para practicar.
- **OCR**:
  - modo «Idéntico», que agrega una capa de texto invisible y deja el aspecto igual;
  - modo «Reconstruido», experimental.
- **Convertir un escaneado a Word editable**: títulos, listas, tablas, encabezado y pie. Los logos, las firmas y los sellos se recortan como imágenes. Una revisión marca las palabras dudosas.
- **Páginas**: unir, separar, rotar, reordenar e insertar.
- **Comprimir**, **marca de agua** y **numeración**.
- **Redacción real**: borra los datos del archivo, no solo los tapa.
- **Formularios** y **comparar versiones**, con un informe en PDF.
- **Procesar por lotes** todos los PDFs de una carpeta: OCR, compresión, marca de agua, numeración o conversión a Word, con un registro.

### Principios

- **El original nunca se modifica.** Siempre se guarda una copia nueva.
- **Fidelidad verificable.** Después de cada guardado se compara el aspecto de las páginas que no se editaron contra el original, y la diferencia de píxeles tiene que ser 0. Si no lo es, se avisa antes de guardar.
- **Nunca falla en silencio.** Si falta algo (una fuente, Tesseract, un paquete), el panel **Faltantes** dice qué es y da el comando listo para copiar. También ofrece instalarlo, siempre después de pedirte confirmación.

## Instalación (para usar la app)

### Recomendada: el instalador

1. Descargá **[PDFStudio-Setup.exe](https://github.com/demian-luda/pdf-studio/releases/latest/download/PDFStudio-Setup.exe)**.
   El link baja siempre la última versión.
2. Hacé doble clic en el archivo descargado, después en **Siguiente** y en **Instalar**. No pide
   permisos de administrador.
3. Al terminar, dejá marcada la casilla **Abrir PDF Studio**. Queda un acceso directo en el
   escritorio y en el menú Inicio.

La primera vez que se abre, una bienvenida corta muestra cómo abrir un PDF, firmar, reconocer
texto e instalar una fuente. Se puede saltear, y se vuelve a ver desde *Herramientas → Bienvenida*.

El instalador ya trae todo (ver *Programas incluidos*), copia la app a
`%LOCALAPPDATA%\Programs\PDF Studio` y agrega PDF Studio a «Abrir con» para los PDF, sin cambiar
tu programa predeterminado.

### Alternativa: el ZIP

1. Descargá **[PDFStudio-windows.zip](https://github.com/demian-luda/pdf-studio/releases/latest/download/PDFStudio-windows.zip)**
   (también la última versión) y descomprimilo completo.
2. Hacé doble clic en **`Instalar.cmd`**. Instala en la misma carpeta y de la misma forma que el
   instalador, así que podés pasar de uno a otro cuando quieras.

Si no querés instalarla, también funciona sin instalar: abrí `PDFStudio\PDFStudio.exe` desde la carpeta descomprimida.

Las versiones anteriores, con su número en el nombre (`PDFStudio-<versión>-Setup.exe`), están en
[Releases](https://github.com/demian-luda/pdf-studio/releases).

### Si Windows muestra un aviso

Si Windows muestra «Windows protegió su PC», es porque esta versión todavía no está firmada. Hacé
clic en *Más información → Ejecutar de todas formas*. Para estar seguro de que el archivo es el
original, compará su SHA-256 con el `SHA256SUMS.txt` del release:

```powershell
Get-FileHash .\PDFStudio-Setup.exe -Algorithm SHA256
```

**Firma de código:** pedimos la firma gratuita para proyectos de código abierto de [SignPath Foundation](https://signpath.org/). Cuando la aprueben, los releases van a decir: *Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/)*. La política de firma está en [CODE_SIGNING.md](CODE_SIGNING.md).

**Para actualizar:** cerrá PDF Studio, descargá el instalador de nuevo (el mismo link) y abrilo. Con el ZIP, descomprimí el nuevo y hacé doble clic en `Instalar.cmd`. Reemplaza la versión anterior; no hace falta desinstalarla, y tus firmas y tu configuración en `%APPDATA%\PDFStudio` se conservan. Qué cambió en cada versión está en [CHANGELOG.md](CHANGELOG.md).

**Para usarlo como lector predeterminado:** clic derecho en cualquier PDF → *Abrir con* → *Elegir otra aplicación* → **PDF Studio** → *Siempre*. El instalador no lo hace por su cuenta.

**Para desinstalar:** *Configuración → Aplicaciones → PDF Studio → Desinstalar*. Se borran la app, los accesos directos y las cachés; las firmas que guardaste y tu configuración quedan en `%APPDATA%\PDFStudio`, por si la volvés a instalar.

### Programas incluidos

PDF Studio funciona completo desde el primer arranque: no hace falta instalar nada más.

| Para qué | Qué | Dónde |
|---|---|---|
| OCR y «A Word editable» | Tesseract 5.5.3 con español e inglés (modelos `tessdata_best`) | Carpeta `tesseract` junto a `PDFStudio.exe` |
| Compresión «máxima» | Ghostscript 10.08.0 | Carpeta `ghostscript` junto a `PDFStudio.exe` |

La app usa siempre estos, aunque haya otros instalados en Windows, y no instala nada en el sistema ni pide permisos de administrador. Si alguno faltara (por ejemplo, si se borró su carpeta), el panel *Faltantes* lo vuelve a bajar con el botón **Instalar**: por HTTPS, desde su fuente oficial, con versión fija y verificado con SHA-256.

## Desarrollo

Requiere Python 3.13. Usá siempre el entorno virtual del proyecto:

```powershell
cd C:\Proyectos\pdf-studio
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # si PowerShell lo bloquea: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install -r requirements.txt
python -m pdf_studio.dependencias.programas   # baja y arma Tesseract y Ghostscript en programas\ (sin administrador)
python -m pdf_studio.app               # abre la app
```

Pruebas:

```powershell
python -m pytest                                   # pruebas automáticas
python tests\robustez_pdfs_reales.py C:\mis-pdfs   # robustez con PDFs reales
```

El script de robustez usa copias temporales de los PDFs, y su informe muestra solo el nombre del archivo, la prueba y el tipo de error, nunca el contenido.

### Armar el .exe para compartir

```powershell
python -m pip install -r requirements-empaquetado.txt
python herramientas\empaquetar.py
```

El script:
- arma la carpeta `dist\PDF Studio\` con PyInstaller, en modo carpeta (*onedir*);
- corre la autoprueba del `.exe` (`PDFStudio.exe --autoprueba resultado.json`), que revisa los recursos, el guardado con fidelidad, las tareas en otro proceso, el corrector, Word, la firma digital, OpenCV, un OCR real con el Tesseract incluido y una compresión con el Ghostscript incluido;
- copia `programas\tesseract` y `programas\ghostscript` al lado del `.exe` (si faltan, primero `python -m pdf_studio.dependencias.programas`);
- genera `dist\PDFStudio-<versión>-windows.zip`, que lleva el instalador, la licencia y `LICENCIAS-TERCEROS.txt`.

El instalador de un solo archivo se arma con [Inno Setup 6](https://jrsoftware.org/isinfo.php) a partir de esa carpeta
(script [`instalador/PDFStudio.iss`](instalador/PDFStudio.iss)):

```powershell
python herramientas\empaquetar.py --setup-desde "dist\PDF Studio"   # → dist\PDFStudio-<versión>-Setup.exe
```

En GitHub Actions, el workflow lo instala en modo silencioso, corre la autoprueba sobre la app instalada
(OCR real y compresión), lo instala encima otra vez y lo desinstala, comprobando que no queden restos salvo
los datos del usuario ([`herramientas/probar_setup.ps1`](herramientas/probar_setup.ps1)). Ese script instala
de verdad: no lo corras en tu PC.

Si querés solo la carpeta, sin el ZIP, agregá `--sin-zip`.

Los releases oficiales no se arman en una computadora personal: los arma GitHub Actions ([`.github/workflows/release.yml`](.github/workflows/release.yml)) a partir del código del repo, al crear un tag `v*`. Ese armado es reproducible:
- Python, los paquetes y las acciones tienen la versión fija;
- la fecha de los archivos es la del commit.

El paso de firma con SignPath ya está en el workflow, desactivado hasta la aprobación (ver [CODE_SIGNING.md](CODE_SIGNING.md)).

### Contribuir

Las contribuciones entran por *pull request*. Quien tenga permiso de escritura en el repo o acceso al proyecto en SignPath tiene que tener activada la **autenticación en dos pasos** en GitHub y en SignPath. Es un requisito de la firma de código.

### Estructura

```
pdf_studio/
  app.py              punto de entrada (también los procesos auxiliares: --tarea, --ocrmypdf, --autoprueba)
  core/               lógica sin interfaz: documento, texto, fuentes, OCR, conversión, firma digital, lotes…
  ui/                 ventana, cinta, visor, diálogos (PySide6)
  dependencias/       detector de faltantes e instalación asistida
  recursos/           íconos Lucide, fuentes libres, diccionarios, logo
instalador/           PDFStudio.iss (Setup), instalar.ps1, desinstalar.ps1, Instalar.cmd
herramientas/         empaquetar.py, generar_iconos_app.py, catálogo de Google Fonts
tests/                pruebas (pytest) y PDFs de ejemplo sin datos reales
```

## Licencia

PDF Studio es software libre bajo la **GNU AGPL-3.0** (ver [LICENSE](LICENSE)). Usa, entre otros:
- PyMuPDF (AGPL-3.0), PySide6 (LGPL-3.0), pikepdf (MPL-2.0), ocrmypdf (MPL-2.0), pyHanko (MIT), python-docx (MIT), OpenCV (Apache-2.0) y spylls (MPL-2.0);
- los íconos Lucide (ISC);
- las fuentes Liberation, Carlito y Caladea (SIL OFL);
- los diccionarios RLA-ES y SCOWL.

El ZIP incluye la lista completa en `LICENCIAS-TERCEROS.txt`.
