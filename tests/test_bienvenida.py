"""Bienvenida del primer arranque y aviso de beta en «Acerca de»."""
from __future__ import annotations

import pytest
from PySide6.QtCore import QSettings

from pdf_studio import URL_REPORTAR
from pdf_studio.ui import bienvenida
from pdf_studio.ui.bienvenida import CLAVE_NO_MOSTRAR, PANTALLAS, DialogoBienvenida, debe_mostrarse


@pytest.fixture
def ajustes(tmp_path):
    return QSettings(str(tmp_path / "ajustes.ini"), QSettings.Format.IniFormat)


def test_cuatro_pantallas_con_lo_basico():
    assert len(PANTALLAS) == 4
    titulos = " ".join(p.titulo for p in PANTALLAS)
    for tema in ("Abrir", "Firmar", "OCR", "fuente"):
        assert tema in titulos
    assert URL_REPORTAR in PANTALLAS[-1].texto


def test_se_muestra_hasta_marcar_no_volver_a_mostrar(qtbot, ajustes):
    assert debe_mostrarse(ajustes)
    d = DialogoBienvenida(ajustes=ajustes)
    qtbot.addWidget(d)
    assert not d.no_mostrar.isChecked()
    d.reject()                                   # «Saltear» sin marcar: vuelve a aparecer
    assert debe_mostrarse(ajustes)
    d = DialogoBienvenida(ajustes=ajustes)
    qtbot.addWidget(d)
    d.no_mostrar.setChecked(True)
    d.reject()
    assert not debe_mostrarse(ajustes)
    assert ajustes.value(CLAVE_NO_MOSTRAR) in (True, "true")


def test_recorrer_las_pantallas(qtbot, ajustes):
    d = DialogoBienvenida(ajustes=ajustes)
    qtbot.addWidget(d)
    assert d.paginas.currentIndex() == 0 and not d.boton_anterior.isEnabled()
    assert d.boton_siguiente.property("primario") and d.boton_siguiente.isDefault()
    for i in range(1, len(PANTALLAS)):
        d.boton_siguiente.click()
        assert d.paginas.currentIndex() == i
    assert d.boton_siguiente.text() == "Empezar" and d.boton_anterior.isEnabled()
    d.boton_anterior.click()
    assert d.paginas.currentIndex() == len(PANTALLAS) - 2
    d.ir_a(len(PANTALLAS) - 1)
    d.boton_siguiente.click()                    # «Empezar» cierra
    assert d.result() == DialogoBienvenida.DialogCode.Accepted


def test_ventana_la_muestra_solo_si_corresponde(qtbot, tmp_path, monkeypatch):
    from pdf_studio.core.imagenes import BibliotecaFirmas
    from pdf_studio.ui.ventana_principal import VentanaPrincipal
    v = VentanaPrincipal(chequear_al_iniciar=False, biblioteca=BibliotecaFirmas(tmp_path / "f"))
    qtbot.addWidget(v)
    mostradas = []
    monkeypatch.setattr(v, "mostrar_bienvenida", lambda: mostradas.append(1))
    monkeypatch.setattr(v, "_cuando_se_vea", lambda f: f())
    monkeypatch.setattr(bienvenida, "debe_mostrarse", lambda ajustes=None: False)
    v.bienvenida_al_arrancar()
    assert mostradas == []
    monkeypatch.setattr(bienvenida, "debe_mostrarse", lambda ajustes=None: True)
    v.bienvenida_al_arrancar()
    assert mostradas == [1]
    # También se puede abrir a mano: está en la paleta de comandos
    assert any(a is v.acc_bienvenida for a, _g in v._acciones)


def test_acerca_de_dice_beta_y_como_reportar(qtbot):
    from PySide6.QtWidgets import QLabel

    from pdf_studio.ui.acerca import DialogoAcerca
    d = DialogoAcerca()
    qtbot.addWidget(d)
    textos = " ".join(l.text() for l in d.findChildren(QLabel))
    assert "Beta" in textos and URL_REPORTAR in textos
    assert d.reportar.openExternalLinks()
