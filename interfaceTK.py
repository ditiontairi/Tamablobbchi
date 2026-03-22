import sys
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

import main


BG        = "#1a120d"
PANEL     = "#1d140f"
BORDER    = "#4a2e1f"
ACCENT    = "#ff8c42"
ACCENT2   = "#ffb066"
TEXT      = "#ffe0c2"
TEXT_DIM  = "#a66a3f"
GOLD      = "#ffb84d"
RED_OBS   = "#cc3333"
MONO      = "Courier"


class NatureScale(tk.Frame):
    def __init__(self, parent, label, from_, to, initial, **kw):
        super().__init__(parent, bg=PANEL, **kw)

        tk.Label(
            self, text=label,
            bg=PANEL, fg=TEXT_DIM,
            font=(MONO, 8), anchor="w"
        ).pack(fill="x")

        row = tk.Frame(self, bg=PANEL)
        row.pack(fill="x")

        self._var = tk.IntVar(value=initial)

        self._scale = tk.Scale(
            row,
            variable    = self._var,
            from_       = from_,
            to          = to,
            orient      = "horizontal",
            showvalue   = False,
            bg          = PANEL,
            fg          = ACCENT,
            troughcolor = BORDER,
            activebackground = ACCENT2,
            highlightthickness = 0,
            bd          = 0,
            sliderlength = 18,
            width       = 8,
        )
        self._scale.pack(side="left", fill="x", expand=True)

        self._lbl_val = tk.Label(
            row, textvariable=self._var,
            bg=PANEL, fg=ACCENT,
            font=(MONO, 10, "bold"), width=6, anchor="e"
        )
        self._lbl_val.pack(side="left")

    @property
    def value(self):
        return self._var.get()

    def bind_change(self, callback):
        self._var.trace_add("write", lambda *_: callback(self._var.get()))


class NatureButton(tk.Button):
    def __init__(self, parent, text, command, accent=False, **kw):
        self._accent = accent
        self._bg_normal = "#7a3e1d" if accent else "#2a1a12"
        self._bg_hover  = "#a6542a" if accent else "#3a2418"
        self._border    = ACCENT    if accent else BORDER

        super().__init__(
            parent,
            text            = text,
            command         = command,
            bg              = self._bg_normal,
            fg              = TEXT,
            activebackground= self._bg_hover,
            activeforeground= TEXT,
            relief          = "flat",
            bd              = 0,
            font            = (MONO, 10),
            cursor          = "hand2",
            padx            = 10,
            pady            = 6,
            **kw
        )
        self.config(
            highlightthickness = 1,
            highlightbackground = self._border,
            highlightcolor      = self._border,
        )
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _): self.config(bg=self._bg_hover)
    def _on_leave(self, _): self.config(bg=self._bg_normal)


class StatBadge(tk.Frame):
    def __init__(self, parent, label, **kw):
        super().__init__(parent, bg="#2a1a12",
                         highlightbackground=BORDER,
                         highlightthickness=1, **kw)

        self._var = tk.StringVar(value="0")

        tk.Label(
            self, textvariable=self._var,
            bg="#2a1a12", fg=ACCENT,
            font=(MONO, 16, "bold")
        ).pack(pady=(6, 0))

        tk.Label(
            self, text=label,
            bg="#2a1a12", fg=TEXT_DIM,
            font=(MONO, 7)
        ).pack(pady=(0, 6))

    def set_value(self, v: int):
        self._var.set(f"{v:,}".replace(",", "\u202f"))


class SimCanvas(tk.Canvas):
    def __init__(self, parent, **kw):
        w, h = main.res
        super().__init__(
            parent,
            width=w, height=h,
            bg=BG,
            bd=0, highlightthickness=2,
            highlightbackground=BORDER,
            cursor="crosshair",
            **kw
        )
        self._photo = None
        self._TAG_MARKERS = "markers"

        self.bind("<Button-1>",   self._on_left_click)
        self.bind("<Button-3>",   self._on_right_click)

    def refresh(self):
        import numpy as np

        arr_uint8 = (main.img * 255).clip(0, 255).astype(np.uint8)
        pil_img   = Image.fromarray(arr_uint8, mode="RGB")
        self._photo = ImageTk.PhotoImage(pil_img)

        self.create_image(0, 0, anchor="nw", image=self._photo, tags="bg")
        self.tag_lower("bg")

        self._draw_markers()

    def _draw_markers(self):
        self.delete(self._TAG_MARKERS)

        w, h = main.res
        r = 5

        for (nx, ny) in main.cities:
            px = int(nx * w)
            py = int((1.0 - ny) * h)
            self.create_oval(
                px-r, py-r, px+r, py+r,
                fill=GOLD, outline="white", width=1,
                tags=self._TAG_MARKERS
            )

        for (nx, ny) in main.obstacles:
            px = int(nx * w)
            py = int((1.0 - ny) * h)
            self.create_rectangle(
                px-r, py-r, px+r, py+r,
                fill=RED_OBS, outline="",
                tags=self._TAG_MARKERS
            )

    def _canvas_to_norm(self, event):
        nx = event.x / main.res[0]
        ny = 1.0 - event.y / main.res[1]
        return nx, ny

    def _on_left_click(self, event):
        nx, ny = self._canvas_to_norm(event)
        main.cities.append((nx, ny))

    def _on_right_click(self, event):
        nx, ny = self._canvas_to_norm(event)
        main.obstacles.append((nx, ny))

        px = int(nx * main.res[0])
        py = int((1.0 - ny) * main.res[1])
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                ox, oy = px + dx, py + dy
                if 0 <= ox < main.res[0] and 0 <= oy < main.res[1]:
                    main.obstacle_pixels.add((ox, oy))
                    main.img[oy, ox] = [0.20, 0.10, 0.10]


class App(tk.Tk):

    TICK_MS = 30

    def __init__(self):
        super().__init__()
        self.title("TAMBLOBBCHI")
        self.configure(bg=BG)
        self.resizable(False, False)

        self._build_layout()
        self._start_loop()

    def _build_layout(self):
        root = tk.Frame(self, bg=BG, padx=20, pady=20)
        root.pack()

        self.canvas = SimCanvas(root)
        self.canvas.grid(row=0, column=0, sticky="nsew")

        panel = tk.Frame(
            root, bg=PANEL, width=240,
            highlightbackground=BORDER, highlightthickness=1,
            padx=16, pady=20
        )
        panel.grid(row=0, column=1, sticky="nsew", padx=(20, 0))
        panel.grid_propagate(False)

        self._build_panel(panel)

    def _build_panel(self, panel):
        pad = dict(pady=4, fill="x")

        tk.Label(
            panel, text="TAMBLOBBCHI",
            bg=PANEL, fg=ACCENT,
            font=(MONO, 20, "bold")
        ).pack(**pad)

        self._sep(panel)

        row1 = tk.Frame(panel, bg=PANEL)
        row1.pack(fill="x", pady=4)

        self.s_pixels = StatBadge(row1, "PIXELS")
        self.s_pixels.pack(side="left", expand=True, fill="both")

        self._sep(panel)

        self.slider = NatureScale(
            panel,
            label   = "VITESSE",
            from_   = 1,
            to      = 5000,
            initial = 900,
        )
        self.slider.pack(fill="x", pady=4)

        self._sep(panel)

        NatureButton(
            panel, "RESET",
            command = main.reset,
            accent  = True
        ).pack(fill="x")

    def _sep(self, parent):
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", pady=8)

    def _tick(self):
        main.step(self.slider.value)

        self.canvas.refresh()

        self.s_pixels.set_value(len(main.pixels))

        self.after(self.TICK_MS, self._tick)

    def _start_loop(self):
        self.after(100, self._tick)


if __name__ == "__main__":
    app = App()
    app.mainloop()