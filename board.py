from typing import Tuple, List, Callable
from enum import Enum


class Operator(Enum):
    GT = (">", lambda a, b: a > b)
    LT = ("<", lambda a, b: a < b)
    EQ = ("==", lambda a, b: a == b)

    def __init__(self, symbol: str, func: Callable[[int, int], bool]):
        self.symbol = symbol
        self.func = func


class Requirement:
    def __init__(self, operator: Operator, number: int):
        if not isinstance(operator, Operator):
            raise ValueError(f"operator must be an Operator enum, got {type(operator).__name__}")
        self.operator = operator
        self.number = number

    def test(self, num: int) -> bool:
        return self.operator.func(num, self.number)


class Direction(Enum):
    LEFT = "left"
    RIGHT = "right"
    UP = "up"
    DOWN = "down"


class PipHalf(Enum):
    A = "a"
    B = "b"


class Cell:
    def __init__(self, overlay: "Overlay | None" = None, up: "Cell | None" = None, down: "Cell | None" = None, left: "Cell | None" = None, right: "Cell | None" = None):
        self.up = up
        self.right = right
        self.down = down
        self.left = left

        self.overlay: "Overlay | None" = overlay
        self.pip: "Pip | None" = None
        self.pip_half: PipHalf | None = None
        self.pip_num: int | None = None

    def is_end(self) -> bool:
        return 3 == ((not self.up) + (not self.right) + (not self.down) + (not self.left))

    def set_overlay(self, overlay: "Overlay"):
        self.overlay = overlay

    def set_pip(self, pip: "Pip", half: PipHalf):
        self.pip = pip
        self.pip_half = half
        self.pip_num = pip.get_nums_by_half(half)

    def clear_pip(self):
        self.pip = None
        self.pip_half = None
        self.pip_num = None

    def get_adjacent_by_direction(self, direction: Direction) -> "Cell | None":
        return {
            Direction.LEFT: self.left,
            Direction.RIGHT: self.right,
            Direction.UP: self.up,
            Direction.DOWN: self.down,
        }[direction]

    def test(self) -> bool:
        if self.overlay is None:
            return True
        return self.overlay.test()


class Overlay:
    def __init__(self, cells: List[Cell], requirement: Requirement):
        self.requirement = requirement
        self.cells = cells

    def test(self) -> bool:
        overlay_sum = sum(cell.pip_num for cell in self.cells if cell.pip_num is not None)
        return self.requirement.test(overlay_sum)

    def is_satisfied(self) -> bool | None:
        filled = all(cell.pip_num is not None for cell in self.cells)
        if not filled:
            return None
        return self.test()


class Board:
    def __init__(self, width: int = 1, height: int = 1):
        if width < 1 or height < 1:
            raise ValueError(f"width and height must be >= 1, got {width}x{height}")
        self.width = width
        self.height = height
        self.grid: List[List[Cell | None]] = [[None] * width for _ in range(height)]

    def add_cell(self, x: int, y: int) -> Cell:
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError(f"({x}, {y}) out of bounds for {self.width}x{self.height} board")
        if self.grid[y][x] is not None:
            raise ValueError(f"Cell already exists at ({x}, {y})")

        cell = Cell()

        if x > 0 and self.grid[y][x - 1] is not None:
            left = self.grid[y][x - 1]
            cell.left = left
            left.right = cell

        if x + 1 < self.width and self.grid[y][x + 1] is not None:
            right = self.grid[y][x + 1]
            cell.right = right
            right.left = cell

        if y > 0 and self.grid[y - 1][x] is not None:
            up = self.grid[y - 1][x]
            cell.up = up
            up.down = cell

        if y + 1 < self.height and self.grid[y + 1][x] is not None:
            down = self.grid[y + 1][x]
            cell.down = down
            down.up = cell

        self.grid[y][x] = cell
        return cell

    def cell_at(self, x: int, y: int) -> Cell | None:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None

    def remove_cell(self, x: int, y: int):
        cell = self.grid[y][x]
        if cell is None:
            return
        cell.clear_pip()
        if cell.overlay:
            cell.overlay.cells.remove(cell)
            cell.overlay = None
        if cell.left:
            cell.left.right = None
        if cell.right:
            cell.right.left = None
        if cell.up:
            cell.up.down = None
        if cell.down:
            cell.down.up = None
        self.grid[y][x] = None

    def cells(self) -> List[Cell]:
        result = []
        for row in self.grid:
            result.extend(c for c in row if c is not None)
        return result

    def assign_overlay(self, overlay: Overlay):
        for cell in overlay.cells:
            cell.set_overlay(overlay)

    def __repr__(self) -> str:
        return f"Board({self.width}x{self.height})"


class Pip:
    def __init__(self, left: int, right: int):
        self.left = left
        self.right = right

    def get_nums(self) -> Tuple[int, int]:
        return (self.left, self.right)

    def get_nums_by_half(self, half: PipHalf) -> int:
        if half == PipHalf.A:
            return self.left
        elif half == PipHalf.B:
            return self.right
        raise ValueError(f"Unknown PipHalf: {half}")

    def set_pip_on_cell(self, cell: Cell, half: PipHalf):
        cell.set_pip(self, half)

    def place_horizontally(self, pivot_cell: Cell, pivot_half: PipHalf):
        self.set_pip_on_cell(pivot_cell, pivot_half)
        if pivot_half == PipHalf.A:
            neighbor: Cell | None = pivot_cell.right
            neighbor_half: PipHalf = PipHalf.B
        else:
            neighbor = pivot_cell.left
            neighbor_half = PipHalf.A
        if neighbor is not None:
            self.set_pip_on_cell(neighbor, neighbor_half)

    def place_vertically(self, pivot_cell: Cell, pivot_half: PipHalf):
        self.set_pip_on_cell(pivot_cell, pivot_half)
        if pivot_half == PipHalf.A:
            neighbor: Cell | None = pivot_cell.down
            neighbor_half: PipHalf = PipHalf.B
        else:
            neighbor = pivot_cell.up
            neighbor_half = PipHalf.A
        if neighbor is not None:
            self.set_pip_on_cell(neighbor, neighbor_half)

    def place_on_grid(self, x: int, y: int, pip_pivot: int, board: Board):
        raise NotImplementedError("place_on_grid is not yet implemented")
