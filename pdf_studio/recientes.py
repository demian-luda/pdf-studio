"""Últimos PDFs abiertos, para la pantalla de inicio.

Se guarda en %APPDATA%\\PDFStudio\\recientes.json, solo en esta PC: la ruta de cada archivo, tal
como se abrió (con sus mayúsculas), nada de su contenido. Se recuerdan los últimos MAX_GUARDADOS;
la pantalla de inicio muestra los que todavía existen.
"""
from __future__ import annotations

import json
import logging
import os
import tempfile
from pathlib import Path

from pdf_studio import config

MAX_GUARDADOS = 20
MAX_MOSTRADOS = 8
_registro = logging.getLogger("pdf_studio")


def _archivo() -> Path:
    return config.DIR_APPDATA / "recientes.json"


def _clave(ruta: str) -> str:
    return os.path.normcase(os.path.abspath(ruta))     # Windows no distingue mayúsculas


def _leer_todo() -> list[str]:
    try:
        datos = json.loads(_archivo().read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as e:
        _registro.warning("No se pudo leer la lista de PDFs recientes: %r", e)
        return []
    if not isinstance(datos, list):
        return []
    return [r for r in datos if isinstance(r, str) and r]


def _escribir(rutas: list[str]) -> None:
    try:
        destino = _archivo()
        destino.parent.mkdir(parents=True, exist_ok=True)
        # Escritura atómica: un corte a mitad de camino no deja el archivo roto
        fd, tmp = tempfile.mkstemp(dir=destino.parent, prefix=".recientes-", suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(rutas, f, ensure_ascii=False)
        os.replace(tmp, destino)
    except OSError as e:
        _registro.warning("No se pudo guardar la lista de PDFs recientes: %r", e)


def leer(cantidad: int = MAX_MOSTRADOS) -> list[Path]:
    """Los últimos PDFs abiertos que todavía existen, del más reciente al más viejo."""
    rutas: list[Path] = []
    if cantidad <= 0:
        return rutas
    for texto in _leer_todo():
        ruta = Path(texto)
        try:
            existe = ruta.is_file()
        except OSError:
            existe = False
        if existe:
            rutas.append(ruta)
            if len(rutas) >= cantidad:
                break
    return rutas


def agregar(ruta: str | Path) -> None:
    """Pone el archivo primero en la lista. Nunca falla: si no se puede escribir, se registra."""
    texto = os.path.abspath(str(ruta))
    clave = _clave(texto)
    rutas = [texto] + [r for r in _leer_todo() if _clave(r) != clave]
    _escribir(rutas[:MAX_GUARDADOS])


def quitar(ruta: str | Path) -> None:
    clave = _clave(str(ruta))
    rutas = _leer_todo()
    restantes = [r for r in rutas if _clave(r) != clave]
    if len(restantes) != len(rutas):
        _escribir(restantes)
