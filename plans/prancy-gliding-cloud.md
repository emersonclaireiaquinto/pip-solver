# Fix OOD Issues in board.py

## Context
`board.py` contains the domain model for a Pips puzzle solver but has multiple OOD violations: inverted grid indexing, off-by-one bounds, back-mutating constructors, no-return methods, string-based operators, and a class name typo. This refactor fixes all issues in a single pass.

## Changes (in dependency order)

### 1. `Requirement` (was `Requirment`)
- Add `Operator` enum (`GT`, `LT`, `EQ`) with symbol + comparison function
- Rename class to `Requirement`, accept `Operator` enum instead of `str`
- `test()` uses enum's built-in comparison

### 2. `Overlay`
- Remove `for cell in self.cells: cell.overlay = self` — caller wires cells
- `test()` returns `bool`, takes no args (computes sum from cells internally)
- Rename internal `self.requirment` → `self.requirement`

### 3. `Cell`
- Remove auto-created default `Overlay` — starts as `None`
- `test()` returns `bool`, guards `overlay is None`
- Add `Direction` and `PipHalf` enums, use in `get_adjacent_by_direction()`/`set_pip()`
- Fix typo: `get_adjecent_by_direction` → `get_adjacent_by_direction`

### 4. `Board`
- Fix grid to row-major: `[[None]*width for _ in range(height)]`
- Fix bounds: `x + 1 < self.width` (was `-2`), same for y
- Fix up/down: `grid[y-1][x]` is up, `grid[y+1][x]` is down (was reversed)
- Add `assign_overlay()` helper, `cell_at()`, bounds validation, `__repr__`

### 5. `Pip`
- Split `place_on_cell()` → `set_pip_on_cell()` (single cell) + `place_horizontally()`/`place_vertically()` (span two cells)
- `get_nums_by_half()` accepts `PipHalf` enum
- Complete `place_on_grid()` stub with proper signature + `NotImplementedError`

## Files
- `/home/emc/Code/pip-solver/board.py` — full rewrite
- `/home/emc/Code/pip-solver/CLAUDE.md` — update to reflect new class names/enums

## Verification
- `uv run python -c "from board import *; b = Board(3,3); c = b.add_cell(1,1); print(c)"` — smoke test imports and basic usage
