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

SLIDER=f"""
QSlider::groove:horizontal{{height:4px;background:{BORDER};}}
QSlider::sub-page:horizontal{{background:{ACCENT};}}
QSlider::handle:horizontal{{width:16px;height:16px;margin:-6px 0;background:{ACCENT};border:2px solid {ACCENT2};border-radius:8px;}}
"""

class Canvas(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(main.res[0],main.res[1])
        self.pix=QPixmap(main.res[0],main.res[1])

    def refresh(self):
        arr=(main.img*255).clip(0,255).astype(np.uint8)
        h,w,c=arr.shape
        qi=QImage(arr.data,w,h,c*w,QImage.Format.Format_RGB888)
        self.pix=QPixmap.fromImage(qi)

        p=QPainter(self.pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        for cx,cy in main.cities:
            x=int(cx*main.res[0])
            y=int((1-cy)*main.res[1])
            p.setBrush(QBrush(QColor("#ffaa33")))
            p.setPen(QPen(QColor("#ffffff"),1))
            p.drawEllipse(x-3,y-3,6,6)

        for ox,oy in main.obstacles:
            x=int(ox*main.res[0])
            y=int((1-oy)*main.res[1])
            p.setBrush(QBrush(QColor("#cc3300")))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRect(x-3,y-3,6,6)

        p.end()
        self.update()

    def paintEvent(self,e):
        p=QPainter(self)
        p.drawPixmap(0,0,self.pix)
        p.setPen(QPen(QColor(BORDER),2))
        p.drawRect(1,1,self.width()-2,self.height()-2)

class Main(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Tamablobbchi")
        self.setStyleSheet(f"background:{BG};color:{TEXT};font-family:'Courier New';")

        root=QHBoxLayout()
        c=QWidget()
        c.setLayout(root)
        self.setCentralWidget(c)

        self.canvas=Canvas()
        root.addWidget(self.canvas)

        panel=QVBoxLayout()
        side=QWidget()
        side.setFixedWidth(220)
        side.setStyleSheet(f"background:{PANEL};border:1px solid {BORDER};border-radius:10px;")
        side.setLayout(panel)
        root.addWidget(side)

        title=QLabel("🔥 TAMABLOBBCHI")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color:{ACCENT};font-size:20px;font-weight:bold;")
        panel.addWidget(title)

        self.pixels=QLabel("Pixels : 0")
        self.front=QLabel("Frontier : 0")

        for l in (self.pixels,self.front):
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l.setStyleSheet(f"color:{TEXT_DIM};font-size:12px;")
            panel.addWidget(l)

        lbl=QLabel("VITESSE")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet(f"color:{TEXT_DIM};font-size:10px;")
        panel.addWidget(lbl)

        self.slider=QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(1)
        self.slider.setMaximum(5000)
        self.slider.setValue(900)
        self.slider.setStyleSheet(SLIDER)
        panel.addWidget(self.slider)

        self.speed=QLabel("900 it/frame")
        self.speed.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.speed.setStyleSheet(f"color:{ACCENT2};")
        panel.addWidget(self.speed)

        self.slider.valueChanged.connect(lambda v:self.speed.setText(f"{v} it/frame"))

        btn=QPushButton("RESET")
        btn.setStyleSheet(f"""
        QPushButton {{
            background:#4a2508;
            color:{TEXT};
            border:1px solid {ACCENT};
            border-radius:6px;
            padding:6px;
        }}
        QPushButton:hover {{
            background:#6a350a;
        }}
        """)
        btn.clicked.connect(main.reset)
        panel.addWidget(btn)

        panel.addStretch()

        self.timer=QTimer()
        self.timer.setInterval(30)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

    def tick(self):
        main.step(self.slider.value())
        self.canvas.refresh()
        self.pixels.setText(f"Pixels : {len(main.pixels)}")
        self.front.setText(f"Frontier : {len(main.frontier)}")

app=QApplication(sys.argv)
app.setStyle("Fusion")
w=Main()
w.show()
sys.exit(app.exec())