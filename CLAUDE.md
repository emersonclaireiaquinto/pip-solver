# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A solver for the New York Times "Pips" puzzle. Pips is a logic game where you place numbered tiles (pips) on a grid, each split into two halves, subject to overlay constraints (e.g., sum of cells in a shaded region > 5).

## Environment

- Package manager: `uv`
- Python version: 3.14 (see `.python-version`)

## Commands

- Run the solver: `uv run python main.py`
- Run with a specific Python file: `uv run python <file.py>`

## Architecture

All domain logic lives in `board.py`. The core data model:

- `Operator` (enum) — `GT`, `LT`, `EQ`. Each holds a symbol and comparison function.
- `Requirement` — an `Operator` + threshold `int`. `test(num)` returns `bool`.
- `Direction` (enum) — `LEFT`, `RIGHT`, `UP`, `DOWN`.
- `PipHalf` (enum) — `LEFT`, `RIGHT`.
- `Cell` — a grid position with neighbor references (`up/down/left/right`), a `pip_num: int | None`, and an optional `Overlay`. `test()` delegates to its overlay (returns `True` if no overlay).
- `Overlay` — a group of `Cell` references + a `Requirement`. `test()` sums `pip_num` across cells and checks the requirement. Does NOT back-assign to cells; use `Board.assign_overlay()` instead.
- `Board` — row-major `grid[y][x]` of `Cell | None`. `add_cell(x, y)` places a cell and links existing neighbors. `assign_overlay(overlay)` wires cells to their overlay. `cell_at(x, y)` for safe lookups.
- `Pip` — a tile with `left`/`right` values. `set_pip_on_cell()` sets one cell; `place_horizontally()`/`place_vertically()` span two adjacent cells. `place_on_grid()` is a stub (`NotImplementedError`).

The solver itself is not yet implemented — `main.py` is a stub.
