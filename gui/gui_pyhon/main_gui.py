import json

from PyQt6 import uic
from PyQt6.QtWidgets import QGraphicsDropShadowEffect, QMainWindow, QPushButton, QFrame
from PyQt6.QtCore import QEvent, Qt, QRect, QSize
from os import path
from PyQt6.QtCore import QEasingCurve, QPropertyAnimation
import gui.static.resources.resource

class MainUi(QMainWindow):

    def __init__(self, ui_path):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        json_file_path = path.join(base_dir, "..", "static", "json", "style.json")

        uic.loadUi(ui_path, self)
        self.showMaximized()

        # List of all your QPushButtons
        self.icon_btn = [
            self.dashboard_icon,
            self.staff_icon,
            self.equipment_icon,
            self.cars_icon,
            self.notif_icon,
            self.settings_icon
        ]

        self.text_btn = [
            self.dashboard_text,
            self.staff_text,
            self.equipment_text,
            self.cars_text,
            self.notif_text,
            self.settings_text
        ]

        self.selected_icon_btn = None
        self.selected_text_btn = None

        with open(json_file_path) as f:
            self.sidebar_animation = json.load(f)

        self.setup_animation()
        self.set_selected(self.icon_btn[0])

        self.exp_sidebar.setHidden(True)


    def setup_animation(self):
        for i in range(len(self.icon_btn)):
            ic_btn = self.icon_btn[i]
            txt_btn = self.text_btn[i]

            self.setup_button_hover_effect(ic_btn)
            self.setup_button_hover_effect(txt_btn)

            ic_btn.clicked.connect(lambda _, b = ic_btn: self.set_selected(b))
            txt_btn.clicked.connect(lambda _, b = txt_btn: self.set_selected(b))

    def setup_button_hover_effect(self, button: QPushButton):
        shadow = QGraphicsDropShadowEffect()
        shadow.setColor(Qt.GlobalColor.black)
        shadow.setBlurRadius(0)  # Start flat
        shadow.setOffset(0, 0)
        button.setGraphicsEffect(shadow)

        # Create animation
        animation = QPropertyAnimation(shadow, b"blurRadius")
        animation.setDuration(200)
        animation.setStartValue(0)
        animation.setEndValue(40)
        animation.setEasingCurve(QEasingCurve.Type.OutQuad)

        # Store references
        button._shadow = shadow
        button._animation = animation

        # Enable hover events
        button.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        button.installEventFilter(self)

    def eventFilter(self, obj, event):
        if isinstance(obj, QPushButton):
            if event.type() == QEvent.Type.Enter:
                # Animate shadow in
                self.do_shade(obj)
            elif event.type() == QEvent.Type.Leave:
                # Animate shadow out
                if obj != self.selected_icon_btn:
                    self.undo_shade(obj)
        return super().eventFilter(obj, event)

    def set_selected(self, button):
        if self.selected_icon_btn:
            self.undo_shade(self.selected_icon_btn)

        if self.selected_text_btn:
            self.undo_shade(self.selected_text_btn)

        index = self.icon_btn.index(button) if button in self.icon_btn else self.text_btn.index(button)
        self.selected_icon_btn = self.icon_btn[index]
        self.selected_text_btn = self.text_btn[index]

        self.do_shade(self.selected_icon_btn)
        self.do_shade(self.selected_text_btn)

    def undo_shade(self, obj):
        obj._animation.setDirection(QPropertyAnimation.Direction.Backward)
        obj._animation.start()
        obj._shadow.setOffset(0, 0)

    def do_shade(self, obj):
        obj._animation.setDirection(QPropertyAnimation.Direction.Forward)
        obj._animation.start()
        obj._shadow.setOffset(0, 8)


