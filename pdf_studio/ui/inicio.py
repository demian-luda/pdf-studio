"""Pantalla de inicio: lo que se ve en el centro de la ventana cuando no hay ningún PDF abierto.
Un botón grande «Abrir PDF», el recordatorio de que se puede arrastrar un PDF y los últimos PDFs
abiertos (un clic, Enter o Espacio los abre). Los colores salen del tema; todo se usa con teclado."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QPalette, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from pdf_studio import NOMBRE_APP, recientes
from pdf_studio.config import DIR_RECURSOS
from pdf_studio.ui import iconos
from pdf_studio.ui.tema import gestor


class EtiquetaRecortada(QLabel):
    """Texto de una línea que, si no entra, se recorta con «…» en el medio (rutas largas)."""

    def __init__(self, texto: str, parent=None):
        super().__init__(texto, parent)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setMinimumWidth(1)

    def paintEvent(self, evento) -> None:
        pintor = QPainter(self)
        texto = self.fontMetrics().elidedText(self.text(), Qt.TextElideMode.ElideMiddle, self.contentsRect().width())
        self.style().drawItemText(pintor, self.contentsRect(), int(self.alignment()), self.palette(),
                                  self.isEnabled(), texto, QPalette.ColorRole.WindowText)


class BotonReciente(QPushButton):
    """Un PDF reciente: el nombre y, abajo, la carpeta en texto suave."""

    def __init__(self, ruta: Path, parent=None):
        super().__init__(parent)
        self.ruta = ruta
        self.setObjectName("item_reciente")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        carpeta = str(ruta.parent)
        self.setToolTip(str(ruta))
        self.setAccessibleName(f"Abrir {ruta.name}")
        self.setAccessibleDescription(f"En {carpeta}")
        capa = QHBoxLayout(self)
        icono = QLabel(self)
        icono.setPixmap(iconos.crear_icono("file-text").pixmap(gestor().tamano_icono(20)))
        textos = QVBoxLayout()
        textos.setSpacing(0)
        self.nombre = EtiquetaRecortada(ruta.name, self)
        self.nombre.setObjectName("nombre_reciente")
        self.carpeta = EtiquetaRecortada(carpeta, self)
        self.carpeta.setObjectName("texto_suave")
        textos.addWidget(self.nombre)
        textos.addWidget(self.carpeta)
        capa.addWidget(icono)
        capa.addLayout(textos, 1)
        for etiqueta in (icono, self.nombre, self.carpeta):
            etiqueta.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            etiqueta.setTextFormat(Qt.TextFormat.PlainText)
        # QPushButton no toma el alto de su layout: se fija (se recalcula al cambiar tema o escala)
        self.setMinimumHeight(capa.sizeHint().height())
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)


class PantallaInicio(QWidget):
    abrir_pedido = Signal()           # el botón «Abrir PDF»
    abrir_ruta = Signal(str)          # un PDF reciente

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("pantalla_inicio")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        afuera = QVBoxLayout(self)
        afuera.setContentsMargins(0, 0, 0, 0)
        desplazable = QScrollArea(self)
        desplazable.setObjectName("pantalla_inicio")
        desplazable.setWidgetResizable(True)
        desplazable.setFrameShape(QScrollArea.Shape.NoFrame)
        afuera.addWidget(desplazable)
        contenido = QWidget()
        contenido.setObjectName("pantalla_inicio")
        desplazable.setWidget(contenido)

        columna = QVBoxLayout()
        columna.setSpacing(12)
        logo = QLabel(self)
        logo.setPixmap(QPixmap(str(DIR_RECURSOS / "logo_64.png")))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setAccessibleName(NOMBRE_APP)
        titulo = QLabel(NOMBRE_APP, self)
        titulo.setObjectName("titulo_inicio")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.boton_abrir = QPushButton("Abrir PDF", self)
        self.boton_abrir.setObjectName("boton_abrir_inicio")
        self.boton_abrir.setProperty("primario", True)
        self.boton_abrir.setToolTip("Abrir un PDF (Ctrl+O)")
        self.boton_abrir.setCursor(Qt.CursorShape.PointingHandCursor)
        iconos.asignar(self.boton_abrir, "folder-open")
        self.boton_abrir.clicked.connect(self.abrir_pedido)
        arrastrar = QLabel("o arrastrá un PDF acá", self)
        arrastrar.setObjectName("texto_suave")
        arrastrar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.titulo_recientes = QLabel("Últimos PDFs abiertos", self)
        self.titulo_recientes.setObjectName("titulo_panel")
        self.lista = QVBoxLayout()
        self.lista.setSpacing(2)
        self.sin_recientes = QLabel("Todavía no abriste ningún PDF. Los que abras van a aparecer acá.", self)
        self.sin_recientes.setObjectName("texto_suave")
        self.sin_recientes.setWordWrap(True)

        columna.addWidget(logo)
        columna.addWidget(titulo)
        columna.addSpacing(8)
        columna.addWidget(self.boton_abrir, 0, Qt.AlignmentFlag.AlignHCenter)
        columna.addWidget(arrastrar)
        columna.addSpacing(24)
        columna.addWidget(self.titulo_recientes)
        columna.addLayout(self.lista)
        columna.addWidget(self.sin_recientes)

        # Una columna angosta, centrada
        fila = QHBoxLayout()
        fila.addStretch(1)
        fila.addLayout(columna, 3)
        fila.addStretch(1)
        capa = QVBoxLayout(contenido)
        capa.addStretch(1)
        capa.addLayout(fila)
        capa.addStretch(2)
        self.botones: list[BotonReciente] = []
        self.actualizar()
        gestor().cambio.connect(self.actualizar)       # los íconos de la lista toman el tema nuevo

    def actualizar(self) -> None:
        """Vuelve a leer la lista de recientes (los que ya no existen no se muestran)."""
        for boton in self.botones:
            self.lista.removeWidget(boton)
            boton.hide()
            boton.deleteLater()
        self.botones = []
        anterior = self.boton_abrir
        for ruta in recientes.leer():
            boton = BotonReciente(ruta, self)
            boton.clicked.connect(lambda _=False, r=str(ruta): self.abrir_ruta.emit(r))
            self.lista.addWidget(boton)
            QWidget.setTabOrder(anterior, boton)
            anterior = boton
            self.botones.append(boton)
        self.sin_recientes.setVisible(not self.botones)

    def showEvent(self, evento) -> None:
        super().showEvent(evento)
        self.actualizar()
