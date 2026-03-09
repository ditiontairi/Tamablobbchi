import sys
import main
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

    def refresh(self):

        img = main.img

        arr = img * 255
        arr = arr.clip(0,255)
        arr = arr.astype(np.uint8)

        h = arr.shape[0]
        w = arr.shape[1]
        c = arr.shape[2]

        qimg = QImage(arr.data,w,h,c*w,QImage.Format.Format_RGB888)

        pix2 = QPixmap.fromImage(qimg)

        self.pix = pix2

        painter = QPainter(self.pix)

        cities = main.cities

        i = 0
        while i < len(cities):

            cx = cities[i][0]
            cy = cities[i][1]

            px = int(cx * self.w)
            py = int((1 - cy) * self.h)

            painter.setBrush(QBrush(QColor("#ffaa33")))
            painter.setPen(QPen(QColor("#ffffff"),1))

            painter.drawEllipse(px-3,py-3,6,6)

            i = i + 1


        obs = main.obstacles

        j = 0
        while j < len(obs):

            ox = obs[j][0]
            oy = obs[j][1]

            px = int(ox * self.w)
            py = int((1 - oy) * self.h)

            painter.setBrush(QBrush(QColor("#cc3300")))
            painter.setPen(Qt.PenStyle.NoPen)

            painter.drawRect(px-3,py-3,6,6)

            j = j + 1

        painter.end()

        self.update()


    def paintEvent(self,e):

        p = QPainter(self)

        p.drawPixmap(0,0,self.pix)

        pen = QPen(QColor(BORDER),2)

        p.setPen(pen)

        p.drawRect(1,1,self.width()-2,self.height()-2)



class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Tamablobbchi")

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

        side.setStyleSheet(f"""
        QWidget{{background:{PANEL};border:1px solid {BORDER};border-radius:10px;}}
        """)

        sideLayout = QVBoxLayout()
        side.setLayout(sideLayout)

        rootLayout.addWidget(side)


        title = QLabel("🔥 TAMABLOBBCHI")

        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title.setStyleSheet(f"""
        color:{ACCENT};
        font-size:20px;
        font-weight:bold;
        """)

        sideLayout.addWidget(title)


        self.labelPixels = QLabel("Pixels : 0")
        self.labelFront = QLabel("Frontier : 0")

        self.labelPixels.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.labelFront.setAlignment(Qt.AlignmentFlag.AlignCenter)

        sideLayout.addWidget(self.labelPixels)
        sideLayout.addWidget(self.labelFront)


        texte = QLabel("VITESSE")
        texte.setAlignment(Qt.AlignmentFlag.AlignCenter)
        texte.setStyleSheet(f"color:{TEXT_DIM};font-size:10px;")

        sideLayout.addWidget(texte)


        self.slider = QSlider(Qt.Orientation.Horizontal)

        self.slider.setMinimum(1)
        self.slider.setMaximum(5000)
        self.slider.setValue(900)

        self.slider.setStyleSheet(f"""
        QSlider::groove:horizontal{{height:4px;background:{BORDER};}}
        QSlider::sub-page:horizontal{{background:{ACCENT};}}
        QSlider::handle:horizontal{{width:16px;height:16px;margin:-6px 0;background:{ACCENT};border:2px solid {ACCENT2};border-radius:8px;}}
        """)

        sideLayout.addWidget(self.slider)


        self.labelSpeed = QLabel("900 it/frame")
        self.labelSpeed.setAlignment(Qt.AlignmentFlag.AlignCenter)

        sideLayout.addWidget(self.labelSpeed)


        def changeSpeed(v):

            texte = str(v)
            texte = texte + " it/frame"

            self.labelSpeed.setText(texte)

        self.slider.valueChanged.connect(changeSpeed)


        btn = QPushButton("RESET")

        btn.setStyleSheet(f"""
        QPushButton{{
        background:#4a2508;
        color:{TEXT};
        border:1px solid {ACCENT};
        border-radius:6px;
        padding:6px;
        }}
        QPushButton:hover{{
        background:#6a350a;
        }}
        """)

        sideLayout.addWidget(btn)

        btn.clicked.connect(main.reset)

        sideLayout.addStretch()


        self.timer = QTimer()

        self.timer.setInterval(30)

        self.timer.timeout.connect(self.updateSim)

        self.timer.start()



    def updateSim(self):

        vitesse = self.slider.value()

        main.step(vitesse)

        self.canvas.refresh()

        nbPixels = len(main.pixels)
        nbFront = len(main.frontier)

        txt1 = "Pixels : " + str(nbPixels)
        txt2 = "Frontier : " + str(nbFront)

        self.labelPixels.setText(txt1)
        self.labelFront.setText(txt2)



app = QApplication(sys.argv)

app.setStyle("Fusion")

fen = MainWindow()

fen.show()

sys.exit(app.exec())