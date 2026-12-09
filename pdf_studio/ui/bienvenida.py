"""Bienvenida del primer arranque: cuatro pantallas cortas con lo básico (abrir un PDF, firmar,
reconocer texto, instalar una fuente que un PDF pide). Es opcional: se puede saltear, y con
«No volver a mostrar» no aparece más. Se vuelve a abrir desde Herramientas → Bienvenida."""
from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QSettings, QSize, Qt
from PySide6.QtWidgets import (QCheckBox, QDialog, QHBoxLayout, QLabel, QPushButton, QStackedWidget, QVBoxLayout,
                               QWidget)

from pdf_studio import NOMBRE_APP, URL_REPORTAR
from pdf_studio.ui import iconos
from pdf_studio.ui.tema import marcar_primario

CLAVE_NO_MOSTRAR = "bienvenida/no_mostrar"


@dataclass(frozen=True)
class Pantalla:
    icono: str
    titulo: str
    texto: str


PANTALLAS = (
    Pantalla("folder-open", "Abrir un PDF",
             "Hacé clic en <b>Abrir</b> (arriba a la izquierda) o arrastrá un PDF a la ventana.<br><br>"
             "También podés hacer clic derecho en cualquier PDF y elegir <b>Abrir con → PDF Studio</b>. "
             "Si abrís varios, cada uno queda en su pestaña.<br><br>"
             "Tranquilidad: <b>tu archivo original nunca se modifica</b>. Al guardar, PDF Studio crea "
             "una copia nueva."),
    Pantalla("signature", "Firmar",
             "En la pestaña <b>Firmar</b>, el botón <b>Firmas</b> guarda tu firma escaneada o fotografiada. "
             "Con <b>Quitar fondo</b> queda transparente, y después la ponés en la página, la movés y la "
             "agrandás con el mouse.<br><br>"
             "Si tenés un certificado digital (.pfx o .p12), <b>Firma digital</b> firma el documento "
             "con validez."),
    Pantalla("scan-text", "Reconocer texto (OCR)",
             "Si el PDF es un escaneo o una foto, no se puede buscar ni copiar el texto. En la pestaña "
             "<b>Herramientas</b>, <b>Reconocer texto (OCR)</b> lo resuelve: el documento se ve igual, "
             "pero el texto se puede buscar, seleccionar y copiar.<br><br>"
             "Funciona en español y en inglés, sin conexión a internet y sin instalar nada más."),
    Pantalla("type", "Si un PDF pide una fuente",
             "Para editar un texto hace falta su tipo de letra. Si falta, PDF Studio te avisa en el panel "
             "<b>Faltantes</b> de la barra de la izquierda.<br><br>"
             "Si la fuente es libre, el botón <b>Instalar</b> la baja y la instala, siempre después de "
             "mostrarte qué es y pedirte confirmación. Si no, te ofrece una parecida.<br><br>"
             f"PDF Studio está en <b>beta</b>: si algo no anda, <a href='{URL_REPORTAR}'>contanos acá</a>."),
)


def _ajustes() -> QSettings:
    return QSettings("PDFStudio", "PDF Studio")


def debe_mostrarse(ajustes: QSettings | None = None) -> bool:
    ajustes = ajustes or _ajustes()
    return str(ajustes.value(CLAVE_NO_MOSTRAR, "false")).lower() not in ("true", "1")


class DialogoBienvenida(QDialog):
    def __init__(self, parent: QWidget | None = None, ajustes: QSettings | None = None):
        super().__init__(parent)
        self._ajustes = ajustes or _ajustes()
        self.setWindowTitle(f"Te damos la bienvenida a {NOMBRE_APP}")
        self.paginas = QStackedWidget(self)
        for i, p in enumerate(PANTALLAS):
            self.paginas.addWidget(self._pagina(p, i))
        self.no_mostrar = QCheckBox("No volver a mostrar", self)
        self.no_mostrar.setChecked(not debe_mostrarse(self._ajustes))
        self.boton_saltar = QPushButton("Saltear", self)
        self.boton_saltar.setToolTip("Cierra la bienvenida (Esc)")
        self.boton_anterior = QPushButton("Anterior", self)
        self.boton_siguiente = QPushButton("Siguiente", self)
        marcar_primario(self.boton_siguiente)
        self.boton_siguiente.setDefault(True)
        self.boton_saltar.clicked.connect(self.reject)
        self.boton_anterior.clicked.connect(lambda: self.ir_a(self.paginas.currentIndex() - 1))
        self.boton_siguiente.clicked.connect(self._siguiente)
        abajo = QHBoxLayout()
        abajo.addWidget(self.no_mostrar)
        abajo.addStretch(1)
        for b in (self.boton_saltar, self.boton_anterior, self.boton_siguiente):
            abajo.addWidget(b)
        capa = QVBoxLayout(self)
        capa.addWidget(self.paginas, 1)
        capa.addLayout(abajo)
        self.finished.connect(self._guardar)
        self.setMinimumSize(560, 380)
        self.ir_a(0)

    def _pagina(self, p: Pantalla, indice: int) -> QWidget:
        w = QWidget(self)
        icono = QLabel(w)
        icono.setPixmap(iconos.crear_icono(p.icono, acento=True).pixmap(QSize(56, 56)))
        icono.setAccessibleName(p.titulo)
        paso = QLabel(f"Paso {indice + 1} de {len(PANTALLAS)}", w)
        paso.setObjectName("texto_suave")
        titulo = QLabel(f"<span style='font-size:16pt; font-weight:600'>{p.titulo}</span>", w)
        texto = QLabel(p.texto, w)
        texto.setWordWrap(True)
        texto.setOpenExternalLinks(True)
        texto.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        texto.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        columna = QVBoxLayout()
        columna.addWidget(paso)
        columna.addWidget(titulo)
        columna.addSpacing(6)
        columna.addWidget(texto, 1)
        fila = QHBoxLayout(w)
        fila.addWidget(icono, 0, Qt.AlignmentFlag.AlignTop)
        fila.addSpacing(12)
        fila.addLayout(columna, 1)
        return w

    def ir_a(self, indice: int) -> None:
        indice = max(0, min(indice, len(PANTALLAS) - 1))
        self.paginas.setCurrentIndex(indice)
        self.boton_anterior.setEnabled(indice > 0)
        ultima = indice == len(PANTALLAS) - 1
        self.boton_siguiente.setText("Empezar" if ultima else "Siguiente")
        self.boton_saltar.setVisible(not ultima)
        self.boton_siguiente.setFocus()

    def _siguiente(self) -> None:
        if self.paginas.currentIndex() >= len(PANTALLAS) - 1:
            self.accept()
        else:
            self.ir_a(self.paginas.currentIndex() + 1)

    def _guardar(self, _resultado: int = 0) -> None:
        self._ajustes.setValue(CLAVE_NO_MOSTRAR, self.no_mostrar.isChecked())
        self._ajustes.sync()
