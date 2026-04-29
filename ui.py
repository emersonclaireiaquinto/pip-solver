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
        self.mode = tk.StringVar(value="cell")

        self._build_ui()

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
        self.width_var = tk.StringVar(value="7")
        ttk.Entry(toolbar, textvariable=self.width_var, width=3).pack(side=tk.LEFT, padx=2)

        ttk.Label(toolbar, text="Height").pack(side=tk.LEFT, padx=2)
        self.height_var = tk.StringVar(value="7")
        ttk.Entry(toolbar, textvariable=self.height_var, width=3).pack(side=tk.LEFT, padx=2)

        ttk.Button(toolbar, text="Create Grid", command=self._create_grid).pack(
            side=tk.LEFT, padx=5
        )

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10
        )

        modes = [
            ("Add Cell", "cell"),
            ("Remove Cell", "remove_cell"),
            ("Overlay", "overlay"),
            ("Pip", "pip"),
            ("Clear Pip", "clear_pip"),
        ]
        for label, val in modes:
            ttk.Radiobutton(toolbar, text=label, variable=self.mode, value=val).pack(
                side=tk.LEFT, padx=5
            )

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

        self.canvas = tk.Canvas(canvas_frame, bg="#eee", width=500, height=500)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        self.sidebar = ttk.Frame(main, width=220)
        self.sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        self._build_overlay_panel()
        self._build_pip_palette()

    # ── Overlay panel ────────────────────────────────────────
    def _build_overlay_panel(self):
        frame = ttk.LabelFrame(self.sidebar, text="Overlays", padding=5)
        frame.pack(fill=tk.X, pady=5)

        self.overlay_listbox = tk.Listbox(frame, height=5)
        self.overlay_listbox.pack(fill=tk.X, pady=2)
        self.overlay_listbox.bind("<<ListboxSelect>>", self._on_overlay_select)

    # ── Pip palette ──────────────────────────────────────────
    def _build_pip_palette(self):
        frame = ttk.LabelFrame(self.sidebar, text="Pips", padding=5)
        frame.pack(fill=tk.BOTH, expand=True, pady=5)

        add_frame = ttk.Frame(frame)
        add_frame.pack(fill=tk.X, pady=2)

        ttk.Label(add_frame, text="A").pack(side=tk.LEFT, padx=2)
        self.pip_a_var = tk.StringVar(value="0")
        ttk.Entry(add_frame, textvariable=self.pip_a_var, width=2).pack(side=tk.LEFT, padx=2)

        ttk.Label(add_frame, text="B").pack(side=tk.LEFT, padx=2)
        self.pip_b_var = tk.StringVar(value="0")
        ttk.Entry(add_frame, textvariable=self.pip_b_var, width=2).pack(side=tk.LEFT, padx=2)

        ttk.Button(add_frame, text="Add", command=self._add_pip).pack(
            side=tk.LEFT, padx=5
        )

        self.pip_canvas = tk.Canvas(frame, bg="#f5f5f5", height=350)
        self.pip_canvas.pack(fill=tk.BOTH, expand=True)
        self.pip_canvas.bind("<Button-1>", self._on_pip_click)
        self._draw_pip_palette()

    # ── Grid creation ────────────────────────────────────────
    def _create_grid(self):
        try:
            w = int(self.width_var.get())
            h = int(self.height_var.get())
        except ValueError:
            messagebox.showerror("Error", "Width and Height must be integers.")
            return

        self.board = Board(w, h)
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
        margin_x = 20
        margin_y = 20

        # Draw grid background
        for x in range(self.board.width):
            for y in range(self.board.height):
                px = margin_x + x * cs
                py = margin_y + y * cs
                cell = self.board.cell_at(x, y)

                if cell is None:
                    # Empty grid slot — draw faint outline
                    self.canvas.create_rectangle(
                        px, py, px + cs, py + cs,
                        fill="#f0f0f0", outline="#ddd", width=1,
                    )
                    continue

                fill = "#fff"
                outline = "#333"
                line_width = 1

                # Overlay coloring
                if cell.overlay:
                    oid = id(cell.overlay)
                    try:
                        color_idx = sorted(self.overlay_cells.keys()).index(oid)
                    except ValueError:
                        color_idx = 0
                    fill = OVERLAY_COLORS[color_idx % len(OVERLAY_COLORS)]
                    sat = cell.overlay.is_satisfied()
                    if sat is True:
                        fill = "#A5D6A7"
                    elif sat is False:
                        fill = "#EF9A9A"

                self.canvas.create_rectangle(
                    px, py, px + cs, py + cs,
                    fill=fill, outline=outline, width=line_width,
                )

                # Draw pip number
                if cell.pip_num is not None:
                    self.canvas.create_text(
                        px + cs // 2, py + cs // 2,
                        text=str(cell.pip_num),
                        font=("Arial", 14, "bold"),
                    )

        # Draw pip domino lines between adjacent cells
        drawn = set()
        for cell in self.board.cells():
            if cell.pip is None:
                continue
            pip = cell.pip
            # Find the other half of this pip
            for other in self.board.cells():
                if other is cell:
                    continue
                if other.pip is pip and (id(cell), id(other)) not in drawn and (id(other), id(cell)) not in drawn:
                    # Find positions
                    cx, cy = None, None
                    ox, oy = None, None
                    for gx in range(self.board.width):
                        for gy in range(self.board.height):
                            if self.board.cell_at(gx, gy) is cell:
                                cx, cy = gx, gy
                            if self.board.cell_at(gx, gy) is other:
                                ox, oy = gx, gy
                    if cx is not None and ox is not None:
                        px1 = margin_x + cx * cs + cs // 2
                        py1 = margin_y + cy * cs + cs // 2
                        px2 = margin_x + ox * cs + cs // 2
                        py2 = margin_y + oy * cs + cs // 2
                        # Draw domino body
                        self.canvas.create_line(
                            px1, py1, px2, py2, fill="#333", width=cs // 2 - 4
                        )
                        # Redraw numbers on top
                        for gx, gy, gcell in [(cx, cy, cell), (ox, oy, other)]:
                            if gcell.pip_num is not None:
                                self.canvas.create_text(
                                    margin_x + gx * cs + cs // 2,
                                    margin_y + gy * cs + cs // 2,
                                    text=str(gcell.pip_num),
                                    font=("Arial", 14, "bold"),
                                )
                        drawn.add((id(cell), id(other)))

    def _draw_pip_palette(self):
        self.pip_canvas.delete("all")
        size = 40
        gap = 5
        cols = 4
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
            self.pip_canvas.create_oval(
                x + 2, y + 2, x + size - 2, y + size - 2,
                outline="#ccc", width=1,
            )
            self.pip_canvas.create_line(mid, y, mid, y + size, fill="#333", width=1)
            self.pip_canvas.create_text(
                mid - size // 4, y + size // 2,
                text=str(pip.left), font=("Arial", 10)
            )
            self.pip_canvas.create_text(
                mid + size // 4, y + size // 2,
                text=str(pip.right), font=("Arial", 10)
            )
            # Small X button to remove
            self.pip_canvas.create_text(
                x + size - 5, y + 4, text="x", font=("Arial", 7), fill="#c00", anchor="ne"
            )

    # ── Canvas click ─────────────────────────────────────────
    def _on_canvas_click(self, event):
        if not self.board:
            return

        cs = self.cell_size
        margin_x = 20
        margin_y = 20
        x = (event.x - margin_x) // cs
        y = (event.y - margin_y) // cs
        cell = self.board.cell_at(x, y)

        if self.mode.get() == "cell":
            if cell is None:
                self.board.add_cell(x, y)
                self._draw_board()
        elif self.mode.get() == "remove_cell":
            if cell is not None:
                self.board.remove_cell(x, y)
                self._update_overlay_listbox()
                self._draw_board()
        elif self.mode.get() == "overlay":
            if cell is not None:
                self._toggle_overlay_cell(cell)
        elif self.mode.get() == "pip":
            if cell is not None:
                self._place_pip(cell)
        elif self.mode.get() == "clear_pip":
            if cell is not None:
                cell.clear_pip()
                self._draw_board()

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
        margin_x = 20
        margin_y = 20
        oid = self.current_overlay_id
        if oid in self.overlay_cells:
            for cell in self.overlay_cells[oid]:
                for x in range(self.board.width):
                    for y in range(self.board.height):
                        if self.board.cell_at(x, y) is cell:
                            px = margin_x + x * cs
                            py = margin_y + y * cs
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

    # ── Pip palette management ───────────────────────────────
    def _add_pip(self):
        try:
            a = int(self.pip_a_var.get())
            b = int(self.pip_b_var.get())
        except ValueError:
            messagebox.showerror("Error", "Enter integers for both halves.")
            return
        self.pips.append(Pip(a, b))
        self._draw_pip_palette()

    # ── Pip placement ────────────────────────────────────────
    def _on_pip_click(self, event):
        size = 40
        gap = 5
        cols = 4
        for idx, pip in enumerate(self.pips):
            col = idx % cols
            row = idx // cols
            x = col * (size + gap) + 5
            y = row * (size + gap) + 5
            # Check delete button
            if x + size - 10 <= event.x <= x + size and y <= event.y <= y + 8:
                self.pips.pop(idx)
                if self.selected_pip is pip:
                    self.selected_pip = None
                self._draw_pip_palette()
                return
            if x <= event.x <= x + size and y <= event.y <= y + size:
                self.selected_pip = pip
                self._draw_pip_palette()
                return

    def _place_pip(self, cell: Cell):
        if not self.selected_pip:
            messagebox.showinfo("Info", "Select a pip from the palette first.")
            return

        # Determine placement direction from cell neighbors
        has_right = cell.right is not None
        has_down = cell.down is not None

        if has_right and has_down:
            # Ask user
            dialog = tk.Toplevel(self.root)
            dialog.title("Direction")
            dialog.geometry("200x100")
            ttk.Label(dialog, text="Place horizontally or vertically?").pack(pady=10)
            btn_frame = ttk.Frame(dialog)
            btn_frame.pack(pady=5)
            def place_h():
                self.selected_pip.place_horizontally(cell, PipHalf.A)
                self._draw_board()
                dialog.destroy()
            def place_v():
                self.selected_pip.place_vertically(cell, PipHalf.A)
                self._draw_board()
                dialog.destroy()
            ttk.Button(btn_frame, text="Horizontal", command=place_h).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Vertical", command=place_v).pack(side=tk.LEFT, padx=5)
        elif has_right:
            self.selected_pip.place_horizontally(cell, PipHalf.A)
            self._draw_board()
        elif has_down:
            self.selected_pip.place_vertically(cell, PipHalf.A)
            self._draw_board()
        else:
            messagebox.showinfo("Info", "Cell has no adjacent cell to place this pip.")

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
