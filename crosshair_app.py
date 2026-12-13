#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
import sys

from PySide6.QtCore import Property, QSettings, Signal, QObject, QByteArray, QUrl, Qt
from PySide6.QtGui import QColor
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtWidgets import (
    QApplication,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

QML = r"""
import QtQuick
import QtQuick.Window
import org.kde.layershell 1.0 as LayerShell

Window {
    id: root
    visible: true
    width: Screen.width
    height: Screen.height
    color: "transparent"

    flags: Qt.FramelessWindowHint
         | Qt.Tool
         | Qt.WindowTransparentForInput
         | Qt.WindowDoesNotAcceptFocus

    LayerShell.Window.layer: LayerShell.Window.LayerOverlay
    LayerShell.Window.anchors: LayerShell.Window.AnchorTop
                             | LayerShell.Window.AnchorBottom
                             | LayerShell.Window.AnchorLeft
                             | LayerShell.Window.AnchorRight
    LayerShell.Window.exclusionZone: 0
    LayerShell.Window.keyboardInteractivity:
        LayerShell.Window.KeyboardInteractivityNone

    Canvas {
        id: canvas
        anchors.fill: parent

        Connections {
            target: crosshair
            function onValuesChanged() {
                canvas.requestPaint()
            }
        }

        onPaint: {
            const ctx = getContext("2d")
            ctx.clearRect(0, 0, width, height)

            const v = crosshair.values
            const cx = width / 2 + v.offset_x
            const cy = height / 2 + v.offset_y
            const size = v.size
            const gap = v.gap
            const thickness = v.thickness

            ctx.globalAlpha = v.opacity / 100
            ctx.strokeStyle = v.color
            ctx.fillStyle = v.color
            ctx.lineWidth = thickness

            if (v.shape === "Dot") {
                const radius = Math.max(2, thickness * 1.5)
                ctx.beginPath()
                ctx.arc(cx, cy, radius, 0, 2 * Math.PI)
                ctx.fill()
            } else if (v.shape === "Circle") {
                ctx.beginPath()
                ctx.arc(cx, cy, size, 0, 2 * Math.PI)
                ctx.stroke()
            } else {
                ctx.beginPath()
                ctx.moveTo(cx - gap - size, cy)
                ctx.lineTo(cx - gap, cy)
                ctx.moveTo(cx + gap, cy)
                ctx.lineTo(cx + gap + size, cy)
                ctx.moveTo(cx, cy - gap - size)
                ctx.lineTo(cx, cy - gap)
                ctx.moveTo(cx, cy + gap)
                ctx.lineTo(cx, cy + gap + size)
                ctx.stroke()
            }
        }
    }
}
"""


class CrosshairState(QObject):
    valuesChanged = Signal()

    def __init__(self):
        super().__init__()
        self._values = {
            "color": "#00ff50",
            "size": 12,
            "gap": 5,
            "thickness": 2,
            "opacity": 90,
            "offset_x": 0,
            "offset_y": 0,
            "shape": "Cross",
        }

    def get_values(self):
        return self._values.copy()

    def set_values(self, values):
        self._values = dict(values)
        self.valuesChanged.emit()

    values = Property(
        "QVariantMap",
        get_values,
        set_values,
        notify=valuesChanged,
    )


class Overlay:
    def __init__(self):
        self.state = CrosshairState()
        self.engine = QQmlApplicationEngine()
        self.engine.rootContext().setContextProperty("crosshair", self.state)
        self.engine.loadData(QByteArray(QML.encode("utf-8")), QUrl("inline.qml"))

        windows = self.engine.rootObjects()
        if not windows:
            raise RuntimeError("Could not load the layer-shell QML overlay.")

        self.window = windows[0]

    @property
    def color(self):
        return QColor(self.state.get_values()["color"])

    @color.setter
    def color(self, color):
        values = self.state.get_values()
        values["color"] = color.name()
        self.state.values = values

    def update_settings(self, **updates):
        values = self.state.get_values()
        values.update(updates)
        self.state.values = values

    def update(self):
        self.state.values = self.state.get_values()

    def isVisible(self):
        return self.window.isVisible()

    def show(self):
        self.window.show()

    def hide(self):
        self.window.hide()


class ControlPanel(QWidget):
    def __init__(self, overlay):
        super().__init__()
        self.overlay = overlay
        self.settings = QSettings("CrosshairOverlay", "Settings")

        self.setWindowTitle("Crosshair settings")
        self.setMinimumWidth(340)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        layout.addLayout(form)

        self.shape = QComboBox()
        self.shape.addItems(["Cross", "Dot", "Circle"])
        form.addRow("Shape", self.shape)

        self.color_button = QPushButton("Choose color…")
        form.addRow("Color", self.color_button)

        self.sliders = {}
        self.add_slider(form, "Size", "size", 1, 60, 12)
        self.add_slider(form, "Center gap", "gap", 0, 30, 5)
        self.add_slider(form, "Thickness", "thickness", 1, 10, 2)
        self.add_slider(form, "Opacity", "opacity", 10, 100, 90)

        # This button sits below Opacity and above the position sliders.
        self.center_button = QPushButton("Center crosshair")
        form.addRow(self.center_button)

        self.add_slider(form, "Horizontal position", "offset_x", -500, 500, 0)
        self.add_slider(form, "Vertical position", "offset_y", -500, 500, 0)

        self.visibility_button = QPushButton("Hide crosshair")
        self.quit_button = QPushButton("Quit")
        layout.addWidget(self.visibility_button)
        layout.addWidget(self.quit_button)

        self.shape.currentTextChanged.connect(self.changed)
        self.color_button.clicked.connect(self.choose_color)
        self.center_button.clicked.connect(self.center_crosshair)

        for slider in self.sliders.values():
            slider.valueChanged.connect(self.changed)

        self.visibility_button.clicked.connect(self.toggle_overlay)
        self.quit_button.clicked.connect(QApplication.instance().quit)

        self.load_settings()
        self.changed()

    def add_slider(self, form, label, key, low, high, default):
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(low, high)
        slider.setValue(int(self.settings.value(key, default)))
        self.sliders[key] = slider
        form.addRow(label, slider)

    def changed(self, *args):
        values = {key: slider.value() for key, slider in self.sliders.items()}
        values["shape"] = self.shape.currentText()

        self.overlay.update_settings(**values)

        for key, value in values.items():
            self.settings.setValue(key, value)

    def center_crosshair(self):
        self.sliders["offset_x"].setValue(0)
        self.sliders["offset_y"].setValue(0)

    def choose_color(self):
        color = QColorDialog.getColor(
            self.overlay.color,
            self,
            "Choose crosshair color",
        )
        if color.isValid():
            self.overlay.color = color
            self.settings.setValue("color", color.name())

    def toggle_overlay(self):
        if self.overlay.isVisible():
            self.overlay.hide()
            self.visibility_button.setText("Show crosshair")
        else:
            self.overlay.show()
            self.visibility_button.setText("Hide crosshair")

    def load_settings(self):
        self.shape.setCurrentText(self.settings.value("shape", "Cross"))
        self.overlay.color = QColor(self.settings.value("color", "#00ff50"))


app = QApplication(sys.argv)
app.setDesktopFileName("crosshair-overlay")

overlay = Overlay()
panel = ControlPanel(overlay)
panel.show()

sys.exit(app.exec())
