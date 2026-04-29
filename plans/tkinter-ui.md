# Tkinter UI for Pips Puzzle Editor

## Context
The domain model in `board.py` is ready. We need a UI to visually create boards, draw overlays with requirements, and place pips. Tkinter (no new deps).

## File: `ui.py`
Single file with a `PipsApp` Tkinter class. `main.py` updated to launch it.

## Layout
- **Top toolbar**: Board width/height entry + "Create" button, mode selector (Overlay / Pip / Clear)
- **Left canvas**: The grid
- **Right sidebar**: Context-sensitive panel — overlay config or pip palette

## Interaction Model

### Creating the board
- Enter width/height, click "Create" → canvas redraws with empty grid cells

### Drawing overlays
1. Select "Overlay" mode, pick an overlay ID (or create new)
2. Click cells to toggle them into the current overlay group (highlighted with colored outline)
3. Click "Set Requirement" → dialog for operator (`>`/`<`/`==`) and number
4. `Board.assign_overlay()` wires it; `Overlay.test()` evaluated on each pip placement

### Placing pips
1. Select "Pip" mode
2. Sidebar shows available pips as numbered tiles (e.g., "1|2", "3|5")
3. Click a pip to select it, then click a cell on the grid
4. Direction toggle (Horizontal / Vertical) determines placement
5. Pip halves rendered as two colored semicircles or split rectangles in the cell

### Clearing
- "Clear" mode: click a cell to remove its pip, click an overlay to remove it

### Constraint feedback
- After each pip placement, evaluate all overlays
- Satisfied overlays: green tint; violated: red tint

## Canvas Drawing
- Cell size: 60px squares, 2px border
- Overlay cells: semi-transparent fill (distinct color per overlay)
- Pip cell: split rectangle showing left/right numbers, font size 14
- Grid drawn via `Canvas.create_rectangle` and `Canvas.create_text`

## Class structure
- `PipsApp(Tk)` — main window, menu, toolbar
- `GridCanvas(Canvas)` — draws board, handles click/drag events
- `OverlayPanel(Frame)` — sidebar for overlay requirement config
- `PipPalette(Frame)` — sidebar for available pip selection

## Verification
- `uv run python main.py` launches the window
- Create a 3×3 board, draw an overlay on 3 cells, place pips, verify constraint colors
