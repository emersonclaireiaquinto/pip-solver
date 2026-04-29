import tkinter as tk
from tkinter import ttk, messagebox
from board import (
    Board, Cell, Overlay, Requirement, Pip, Operator, PipHalf,
)
from typing import List, Dict


OVERLAY_COLORS = [
    "#FFE0B2", "#B3E5FC", "#C8E6C9", "#E1BEE7",
    "#FFECB3", "#B2EBF2", "#F8BBD0", "#DCEDC8",
]


class PipsApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Pips Solver")
        self.board: Board | None = None
        self.cell_size = 60
        self.overlays: List[Overlay] = []
        self.overlay_cells: Dict[int, List[Cell]] = {}
        self.current_overlay_id = 0
        self.pips: List[Pip] = []
        self.selected_pip: Pip | None = None
        self.mode = tk.StringVar(value="overlay")
        self.pip_direction = tk.StringVar(value="horizontal")

        self._build_ui()
        self._create_default_pips()

    def run(self):
        self.root.mainloop()

    def _build_ui(self):
        self._build_toolbar()
        self._build_main_area()

    # ── Toolbar ──────────────────────────────────────────────
    def _build_toolbar(self):
        toolbar = ttk.Frame(self.root, padding=5)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(toolbar, text="Width").pack(side=tk.LEFT, padx=2)
        self.width_var = tk.StringVar(value="5")
        ttk.Entry(toolbar, textvariable=self.width_var, width=3).pack(side=tk.LEFT, padx=2)

        ttk.Label(toolbar, text="Height").pack(side=tk.LEFT, padx=2)
        self.height_var = tk.StringVar(value="5")
        ttk.Entry(toolbar, textvariable=self.height_var, width=3).pack(side=tk.LEFT, padx=2)

        ttk.Button(toolbar, text="Create Board", command=self._create_board).pack(
            side=tk.LEFT, padx=5
        )

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10
        )

        modes = [
            ("Overlay", "overlay"),
            ("Pip", "pip"),
            ("Clear Pip", "clear_pip"),
            ("Clear Overlay", "clear_overlay"),
        ]
        for label, val in modes:
            ttk.Radiobutton(toolbar, text=label, variable=self.mode, value=val).pack(
                side=tk.LEFT, padx=5
            )

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10
        )

        ttk.Label(toolbar, text="Pip direction").pack(side=tk.LEFT, padx=2)
        for label, val in [("Horizontal", "horizontal"), ("Vertical", "vertical")]:
            ttk.Radiobutton(
                toolbar, text=label, variable=self.pip_direction, value=val
            ).pack(side=tk.LEFT, padx=5)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10
        )

        ttk.Button(toolbar, text="Set Req", command=self._set_overlay_requirement).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(toolbar, text="New Group", command=self._new_overlay_group).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(toolbar, text="Check", command=self._check_overlays).pack(
            side=tk.LEFT, padx=5
        )

    # ── Main area (canvas + sidebar) ─────────────────────────
    def _build_main_area(self):
        main = ttk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        canvas_frame = ttk.Frame(main)
        canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(canvas_frame, bg="#fff", width=400, height=400)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        self.sidebar = ttk.Frame(main, width=200)
        self.sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        self._build_overlay_panel()
        self._build_pip_palette()

    # ── Overlay panel ────────────────────────────────────────
    def _build_overlay_panel(self):
        frame = ttk.LabelFrame(self.sidebar, text="Overlays", padding=5)
        frame.pack(fill=tk.X, pady=5)

        self.overlay_listbox = tk.Listbox(frame, height=6)
        self.overlay_listbox.pack(fill=tk.X, pady=2)
        self.overlay_listbox.bind("<<ListboxSelect>>", self._on_overlay_select)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Rename", command=self._new_overlay_group).pack(
            side=tk.LEFT, padx=2
        )

    # ── Pip palette ──────────────────────────────────────────
    def _build_pip_palette(self):
        frame = ttk.LabelFrame(self.sidebar, text="Pip Palette", padding=5)
        frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.pip_canvas = tk.Canvas(frame, bg="#f5f5f5", height=300)
        self.pip_canvas.pack(fill=tk.BOTH, expand=True)
        self.pip_canvas.bind("<Button-1>", self._on_pip_click)
        self._draw_pip_palette()

    def _create_default_pips(self):
        for i in range(1, 10):
            self.pips.append(Pip(i, i))

    # ── Board creation ───────────────────────────────────────
    def _create_board(self):
        try:
            w = int(self.width_var.get())
            h = int(self.height_var.get())
        except ValueError:
            messagebox.showerror("Error", "Width and Height must be integers.")
            return

        self.board = Board(w, h)
        for x in range(w):
            for y in range(h):
                self.board.add_cell(x, y)
        self.overlays = []
        self.overlay_cells = {}
        self.current_overlay_id = 0
        self._update_overlay_listbox()
        self._draw_board()

    # ── Drawing ──────────────────────────────────────────────
    def _draw_board(self):
        self.canvas.delete("all")
        if not self.board:
            return

        cs = self.cell_size
        for x in range(self.board.width):
            for y in range(self.board.height):
                cell = self.board.cell_at(x, y)
                if not cell:
                    continue
                px, py = x * cs, y * cs
                fill = "#fff"
                outline = "#333"
                width = 1

                if cell.overlay:
                    oid = id(cell.overlay)
                    color_idx = list(self.overlay_cells.keys()).index(oid)
                    fill = OVERLAY_COLORS[color_idx % len(OVERLAY_COLORS)]
                    sat = cell.overlay.is_satisfied()
                    if sat is True:
                        fill = "#A5D6A7"
                    elif sat is False:
                        fill = "#EF9A9A"

                self.canvas.create_rectangle(
                    px, py, px + cs, py + cs, fill=fill, outline=outline, width=width
                )

                if cell.pip_num is not None:
                    self.canvas.create_text(
                        px + cs // 2, py + cs // 2, text=str(cell.pip_num), font=("Arial", 14, "bold")
                    )
                    if cell.pip_half == PipHalf.LEFT:
                        self.canvas.create_line(
                            px + cs, py, px + cs, py + cs, fill="#333", width=1
                        )
                    else:
                        self.canvas.create_line(
                            px, py + cs // 2, px + cs, py + cs // 2, fill="#333", width=1
                        )

    def _draw_pip_palette(self):
        self.pip_canvas.delete("all")
        size = 40
        gap = 5
        cols = 3
        for idx, pip in enumerate(self.pips):
            col = idx % cols
            row = idx // cols
            x = col * (size + gap) + 5
            y = row * (size + gap) + 5
            selected = pip is self.selected_pip
            color = "#90CAF9" if selected else "#fff"
            outline = "#1565C0" if selected else "#999"
            self.pip_canvas.create_rectangle(
                x, y, x + size, y + size, fill=color, outline=outline, width=2
            )
            mid = x + size // 2
            self.pip_canvas.create_line(mid, y, mid, y + size, fill="#333", width=1)
            self.pip_canvas.create_text(
                mid - size // 4, y + size // 2, text=str(pip.left), font=("Arial", 10)
            )
            self.pip_canvas.create_text(
                mid + size // 4, y + size // 2, text=str(pip.right), font=("Arial", 10)
            )

    # ── Canvas click ─────────────────────────────────────────
    def _on_canvas_click(self, event):
        if not self.board:
            return

        cs = self.cell_size
        x = event.x // cs
        y = event.y // cs
        cell = self.board.cell_at(x, y)
        if not cell:
            return

        if self.mode.get() == "overlay":
            self._toggle_overlay_cell(cell)
        elif self.mode.get() == "pip":
            self._place_pip(cell)
        elif self.mode.get() == "clear_pip":
            cell.clear_pip()
            self._draw_board()
        elif self.mode.get() == "clear_overlay":
            self._clear_cell_overlay(cell)

    # ── Overlay cell toggle ──────────────────────────────────
    def _toggle_overlay_cell(self, cell: Cell):
        oid = self.current_overlay_id
        if oid not in self.overlay_cells:
            self.overlay_cells[oid] = []
        group = self.overlay_cells[oid]
        if cell in group:
            group.remove(cell)
        else:
            group.append(cell)
        self._draw_overlay_selection()

    def _draw_overlay_selection(self):
        self._draw_board()
        cs = self.cell_size
        oid = self.current_overlay_id
        if oid in self.overlay_cells:
            for cell in self.overlay_cells[oid]:
                for x in range(self.board.width):
                    for y in range(self.board.height):
                        if self.board.cell_at(x, y) is cell:
                            px, py = x * cs, y * cs
                            self.canvas.create_rectangle(
                                px + 2, py + 2, px + cs - 2, py + cs - 2,
                                outline="#1565C0", width=2, dash=(4, 2),
                            )

    # ── Overlay group management ─────────────────────────────
    def _new_overlay_group(self):
        self.current_overlay_id += 1
        self.overlay_cells[self.current_overlay_id] = []
        self._update_overlay_listbox()
        self._draw_overlay_selection()

    def _update_overlay_listbox(self):
        self.overlay_listbox.delete(0, tk.END)
        for oid in sorted(self.overlay_cells.keys()):
            cells = self.overlay_cells[oid]
            existing = any(
                o for o in self.overlays
                if id(o) == oid
            )
            label = f"Group {oid} ({len(cells)} cells)"
            if existing:
                o = next(o for o in self.overlays if id(o) == oid)
                label = f"Group {oid}: {o.requirement.operator.symbol}{o.requirement.number}"
            self.overlay_listbox.insert(tk.END, label)

    def _on_overlay_select(self, event):
        selection = self.overlay_listbox.curselection()
        if selection:
            idx = selection[0]
            oid = sorted(self.overlay_cells.keys())[idx]
            self.current_overlay_id = oid

    def _set_overlay_requirement(self):
        oid = self.current_overlay_id
        cells = self.overlay_cells.get(oid, [])
        if not cells:
            messagebox.showinfo("Info", "Select cells for an overlay group first.")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Set Requirement")
        dialog.geometry("250x150")

        ttk.Label(dialog, text="Operator").pack(pady=5)
        op_var = tk.StringVar(value=">")
        for op in [">", "<", "=="]:
            ttk.Radiobutton(dialog, text=op, variable=op_var, value=op).pack()

        ttk.Label(dialog, text="Number").pack(pady=5)
        num_var = tk.StringVar(value="5")
        ttk.Entry(dialog, textvariable=num_var, width=5).pack()

        def apply_req():
            try:
                num = int(num_var.get())
            except ValueError:
                messagebox.showerror("Error", "Number must be an integer.")
                return
            op_map = {">": Operator.GT, "<": Operator.LT, "==": Operator.EQ}
            req = Requirement(op_map[op_var.get()], num)
            overlay = Overlay(cells, req)
            self.board.assign_overlay(overlay)
            self.overlays.append(overlay)
            self._update_overlay_listbox()
            self._draw_board()
            dialog.destroy()

        ttk.Button(dialog, text="Apply", command=apply_req).pack(pady=10)

    def _clear_cell_overlay(self, cell: Cell):
        for oid, cells in list(self.overlay_cells.items()):
            if cell in cells:
                cells.remove(cell)
                if not cells:
                    del self.overlay_cells[oid]
                break
        if cell.overlay:
            cell.overlay = None
        self.overlays = [o for o in self.overlays if cell not in o.cells]
        self._update_overlay_listbox()
        self._draw_board()

    # ── Pip placement ────────────────────────────────────────
    def _on_pip_click(self, event):
        size = 40
        gap = 5
        cols = 3
        for idx, pip in enumerate(self.pips):
            col = idx % cols
            row = idx // cols
            x = col * (size + gap) + 5
            y = row * (size + gap) + 5
            if x <= event.x <= x + size and y <= event.y <= y + size:
                self.selected_pip = pip
                self._draw_pip_palette()
                return

    def _place_pip(self, cell: Cell):
        if not self.selected_pip:
            messagebox.showinfo("Info", "Select a pip from the palette first.")
            return

        if self.pip_direction.get() == "horizontal":
            self.selected_pip.place_horizontally(cell, PipHalf.LEFT)
        else:
            self.selected_pip.place_vertically(cell, PipHalf.LEFT)
        self._draw_board()

    # ── Check ────────────────────────────────────────────────
    def _check_overlays(self):
        results = []
        for overlay in self.overlays:
            sat = overlay.is_satisfied()
            if sat is True:
                status = "Satisfied"
            elif sat is False:
                status = "Violated"
            else:
                status = "Incomplete"
            results.append(f"{overlay}: {status}")
        if not results:
            messagebox.showinfo("Check", "No overlays defined.")
        else:
            messagebox.showinfo("Check", "\n".join(results))
        self._draw_board()


def run():
    app = PipsApp()
    app.run()
