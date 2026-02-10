import taichi as ti
import numpy as np
import random

gui = ti.GUI('AHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH', (640, 360))

begin = [0.1, 0.1]
end = [0.9, 0.9]
while gui.running:
    gui.line(begin, end, radius=1, color=0x068587)
    gui.show()