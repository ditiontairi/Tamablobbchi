import sys
import prout as main
import numpy as np

from PyQt6.QtWidgets import QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QSlider,QPushButton
from PyQt6.QtCore import Qt,QTimer
from PyQt6.QtGui import QImage,QPixmap,QPainter,QColor,QPen,QBrush

BG="#1a0f05"
PANEL="#261507"
BORDER="#8c4a00"
ACCENT="#ff8c00"
ACCENT2="#ffb347"
TEXT="#ffe6c4"
TEXT_DIM="#a8743c"

class Canvas(QWidget):

    def __init__(self):
        super().__init__()
        w = main.res[0]
        h = main.res[1]
        self.w = w
        self.h = h
        self.setFixedSize(w,h)
        self.pix = QPixmap(w,h)
        self.pix.fill(QColor("#0a0508"))

    def refresh(self):
        img = main.img
        arr = (img * 255).clip(0, 255).astype(np.uint8)
        h = arr.shape[0]
        w = arr.shape[1]
        qimg = QImage(arr.tobytes(), w, h, 3*w, QImage.Format.Format_RGB888)
        self.pix = QPixmap.fromImage(qimg)
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.drawPixmap(0, 0, self.pix)
        p.setPen(QPen(QColor(BORDER), 2))
        p.drawRect(1, 1, self.width()-2, self.height()-2)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tamablobbchi 3D - Metaballs")
        self.setStyleSheet(f"""
        QMainWindow{{background:{BG};color:{TEXT};font-family:'Courier New';}}
        QWidget{{font-family:'Courier New';}}
        """)

        rootWidget = QWidget()
        self.setCentralWidget(rootWidget)
        rootLayout = QHBoxLayout()
        rootWidget.setLayout(rootLayout)

        self.canvas = Canvas()
        rootLayout.addWidget(self.canvas)

        side = QWidget()
        side.setFixedWidth(220)
        side.setStyleSheet(f"QWidget{{background:{PANEL};border:1px solid {BORDER};border-radius:10px;}}")
        sideLayout = QVBoxLayout()
        side.setLayout(sideLayout)
        rootLayout.addWidget(side)

        title = QLabel("TAMABLOBBCHI\nMETABALLS 3D")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color:{ACCENT};font-size:15px;font-weight:bold;")
        sideLayout.addWidget(title)

        self.labelBalls = QLabel("Metaballs : 1")
        self.labelFront = QLabel("Frontier : 1")
        for lbl in [self.labelBalls, self.labelFront]:
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(f"color:{TEXT};")
            sideLayout.addWidget(lbl)

        texte = QLabel("VITESSE")
        texte.setAlignment(Qt.AlignmentFlag.AlignCenter)
        texte.setStyleSheet(f"color:{TEXT_DIM};font-size:10px;")
        sideLayout.addWidget(texte)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(1)
        self.slider.setMaximum(30)
        self.slider.setValue(5)
        self.slider.setStyleSheet(f"""
        QSlider::groove:horizontal{{height:4px;background:{BORDER};}}
        QSlider::sub-page:horizontal{{background:{ACCENT};}}
        QSlider::handle:horizontal{{width:16px;height:16px;margin:-6px 0;background:{ACCENT};border:2px solid {ACCENT2};border-radius:8px;}}
        """)
        sideLayout.addWidget(self.slider)

        self.labelSpeed = QLabel("20 it/frame")
        self.labelSpeed.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.labelSpeed.setStyleSheet(f"color:{TEXT};")
        sideLayout.addWidget(self.labelSpeed)

        self.slider.valueChanged.connect(lambda v: self.labelSpeed.setText(f"{v} it/frame"))

        btn = QPushButton("RESET")
        btn.setStyleSheet(f"""
        QPushButton{{background:#4a2508;color:{TEXT};border:1px solid {ACCENT};border-radius:6px;padding:6px;}}
        QPushButton:hover{{background:#6a350a;}}
        """)
        sideLayout.addWidget(btn)
        btn.clicked.connect(main.reset)

        info = QLabel("Metaballs : les spheres\nse fondent ensemble\npour faire un vrai blob\nflasque et visqueux !")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setStyleSheet(f"color:{TEXT_DIM};font-size:9px;")
        sideLayout.addWidget(info)

        sideLayout.addStretch()

        self.timer = QTimer()
        self.timer.setInterval(30)
        self.timer.timeout.connect(self.updateSim)
        self.timer.start()

    def updateSim(self):
        vitesse = self.slider.value()
        main.step(vitesse)
        self.canvas.refresh()
        self.labelBalls.setText(f"Metaballs : {len(main.blob_centers)}")
        self.labelFront.setText(f"Frontier : {len(main.frontier)}")


app = QApplication(sys.argv)
app.setStyle("Fusion")
fen = MainWindow()
fen.show()
sys.exit(app.exec())