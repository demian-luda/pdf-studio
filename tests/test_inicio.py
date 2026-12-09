"""Pantalla de inicio (sin ningún PDF abierto), lista de últimos PDFs y pestaña de la cinta al
arrancar."""
from __future__ import annotations

import json

from PySide6.QtCore import QSettings, Qt

from pdf_studio import recientes
from pdf_studio.ui.ventana_principal import CLAVE_YA_ARRANCO, PESTANA_EDITAR, PESTANA_VER


# ---------------------------------------------------------------------- lista de recientes
def test_recientes_el_ultimo_primero_sin_repetir_y_solo_los_que_existen(tmp_path):
    a, b, c = (tmp_path / n for n in ("a.pdf", "B.pdf", "c.pdf"))
    for r in (a, b, c):
        r.write_bytes(b"%PDF-1.4")
    recientes.agregar(a)
    recientes.agregar(b)
    recientes.agregar(c)
    recientes.agregar(str(a).upper())          # Windows no distingue mayúsculas: no se repite
    assert [r.name.lower() for r in recientes.leer()] == ["a.pdf", "c.pdf", "b.pdf"]
    c.unlink()
    assert [r.name for r in recientes.leer()] == ["A.PDF", "B.pdf"] or \
        [r.name.lower() for r in recientes.leer()] == ["a.pdf", "b.pdf"]
    recientes.quitar(b)
    assert [r.name.lower() for r in recientes.leer()] == ["a.pdf"]
    assert len(recientes.leer(cantidad=0)) == 0


def test_recientes_guarda_solo_rutas_y_tiene_tope(tmp_path):
    for i in range(recientes.MAX_GUARDADOS + 5):
        (tmp_path / f"{i}.pdf").write_bytes(b"%PDF-1.4")
        recientes.agregar(tmp_path / f"{i}.pdf")
    datos = json.loads(recientes._archivo().read_text(encoding="utf-8"))
    assert len(datos) == recientes.MAX_GUARDADOS and all(isinstance(r, str) for r in datos)
    assert len(recientes.leer()) == recientes.MAX_MOSTRADOS


def test_recientes_roto_no_rompe_nada():
    recientes._archivo().parent.mkdir(parents=True, exist_ok=True)
    recientes._archivo().write_text("{no es json", encoding="utf-8")
    assert recientes.leer() == []
    recientes._archivo().write_text('{"a": 1}', encoding="utf-8")
    assert recientes.leer() == []


# ---------------------------------------------------------------------- pantalla de inicio
def test_sin_pdf_se_ve_la_pantalla_de_inicio(ventana, copia_pdf):
    assert ventana.pila_centro.currentWidget() is ventana.inicio
    assert ventana.inicio.boton_abrir.text() == "Abrir PDF"
    assert ventana.inicio.boton_abrir.property("primario")
    textos = [w.text() for w in ventana.inicio.findChildren(type(ventana.etiqueta_pagina))]
    assert "o arrastrá un PDF acá" in textos
    # Al abrir un PDF se ve el visor, y al cerrarlo vuelve la pantalla de inicio
    ventana.abrir(copia_pdf("tablas.pdf"))
    assert ventana.pila_centro.currentWidget() is ventana.visor
    ventana.cerrar_documento()
    assert ventana.pila_centro.currentWidget() is ventana.inicio


def test_la_lista_muestra_los_ultimos_abiertos_y_un_clic_los_abre(ventana, copia_pdf, qtbot):
    a, b = copia_pdf("tablas.pdf"), copia_pdf("texto_varias_paginas.pdf")
    ventana.abrir(a)
    ventana.abrir(b)
    ventana.cerrar_todas()
    assert ventana.pila_centro.currentWidget() is ventana.inicio
    botones = ventana.inicio.botones
    assert [x.ruta.name for x in botones] == ["texto_varias_paginas.pdf", "tablas.pdf"]
    assert botones[0].accessibleName() == "Abrir texto_varias_paginas.pdf"
    assert not ventana.inicio.sin_recientes.isVisibleTo(ventana.inicio)
    qtbot.mouseClick(botones[1], Qt.MouseButton.LeftButton)
    assert ventana.documento is not None and ventana.documento.ruta_original.name == "tablas.pdf"
    assert ventana.pila_centro.currentWidget() is ventana.visor


def test_sin_recientes_lo_dice(ventana):
    assert ventana.inicio.botones == []
    assert ventana.inicio.sin_recientes.isVisibleTo(ventana.inicio)


def test_un_reciente_que_ya_no_existe_avisa_y_sale_de_la_lista(ventana, copia_pdf):
    a = copia_pdf("tablas.pdf")
    ventana.abrir(a)
    ventana.cerrar_documento()
    a.unlink()
    assert not ventana.abrir_reciente(str(a))
    assert ventana.mensajes and ventana.mensajes[-1][0] == "No se encontró el PDF"
    assert recientes.leer() == [] and ventana.inicio.botones == []


def test_inicio_se_usa_con_teclado(ventana, copia_pdf, qtbot):
    a = copia_pdf("tablas.pdf")
    ventana.abrir(a)
    ventana.cerrar_documento()
    boton_abrir, reciente = ventana.inicio.boton_abrir, ventana.inicio.botones[0]
    for w in (boton_abrir, reciente):
        assert w.focusPolicy() & Qt.FocusPolicy.TabFocus
    assert boton_abrir.nextInFocusChain() is reciente or reciente in _cadena_de_foco(boton_abrir, 6)
    # Enter / Espacio sobre un reciente lo abren
    reciente.setFocus()
    qtbot.keyClick(reciente, Qt.Key.Key_Space)
    assert ventana.documento is not None and ventana.documento.ruta_original.name == "tablas.pdf"


def _cadena_de_foco(widget, pasos: int) -> list:
    cadena, w = [], widget
    for _ in range(pasos):
        w = w.nextInFocusChain()
        cadena.append(w)
    return cadena


def test_el_boton_abrir_pide_un_archivo(ventana, copia_pdf, monkeypatch):
    a = copia_pdf("tablas.pdf")
    monkeypatch.setattr(ventana, "_pedir_ruta_abrir", lambda: str(a))
    ventana.inicio.boton_abrir.click()
    assert ventana.documento is not None and ventana.documento.ruta_original.name == "tablas.pdf"


def test_inicio_toma_los_colores_del_tema(ventana):
    from pathlib import Path
    from pdf_studio.ui.tema import CLARO, OSCURO, hoja_de_estilos
    for paleta in (CLARO, OSCURO):
        hoja = hoja_de_estilos(paleta, 1.0)
        assert "QPushButton#item_reciente:focus" in hoja
        assert paleta.fondo in hoja.split("#pantalla_inicio {", 1)[1].split("}", 1)[0]
    fuente = (Path(__file__).resolve().parent.parent / "pdf_studio" / "ui" / "inicio.py").read_text(encoding="utf-8")
    assert "setStyleSheet" not in fuente and "QColor(" not in fuente     # nada de colores fijos


# ---------------------------------------------------------------------- pestaña de la cinta
def _ajustes(tmp_path) -> QSettings:
    return QSettings(str(tmp_path / "ajustes.ini"), QSettings.Format.IniFormat)


def test_cinta_en_ver_sin_pdf_y_en_el_primer_arranque(ventana, copia_pdf, tmp_path):
    pestanas = ventana.encabezado.pestanas
    assert pestanas.tabText(PESTANA_VER) == "Ver" and pestanas.tabText(PESTANA_EDITAR) == "Editar"
    assert pestanas.currentIndex() == PESTANA_VER            # la ventana nace sin PDF
    ajustes = _ajustes(tmp_path)
    # Primer arranque, aunque se haya abierto un PDF con doble clic: «Ver»
    ventana.abrir(copia_pdf("tablas.pdf"))
    ventana.preparar_arranque(ajustes)
    assert pestanas.currentIndex() == PESTANA_VER
    assert str(ajustes.value(CLAVE_YA_ARRANCO)).lower() == "true"
    # Los siguientes con un PDF: «Editar», como antes
    ventana.preparar_arranque(ajustes)
    assert pestanas.currentIndex() == PESTANA_EDITAR
    # Al cerrar el último PDF, vuelve a «Ver»
    ventana.cerrar_documento()
    assert pestanas.currentIndex() == PESTANA_VER
    # Arranque sin PDF: «Ver», con el foco en «Abrir PDF»
    pestanas.setCurrentIndex(PESTANA_EDITAR)
    ventana.preparar_arranque(ajustes)
    assert pestanas.currentIndex() == PESTANA_VER


def test_app_llama_a_preparar_arranque():
    from pathlib import Path
    app = (Path(__file__).resolve().parent.parent / "pdf_studio" / "app.py").read_text(encoding="utf-8")
    assert app.index("ventana.abrir(rutas[0])") < app.index("ventana.preparar_arranque()") < app.index("app.exec()")
