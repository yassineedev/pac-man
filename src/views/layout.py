from dataclasses import dataclass


@dataclass(frozen=True)
class Layout:
    """Pixel representation of the maze inside the window
    """
    cell_size: int
    maze_offset_x: int
    maze_offset_y: int
    cols: int
    rows: int
    hud_top: int

    def cell_origin(self, col: int, row: int) -> tuple[int, int]:
        """returns the top left pixel of the cell (col, row)."""
        x = self.maze_offset_x + col * self.cell_size
        y = self.maze_offset_y + row * self.cell_size
        return (x, y)

    def cell_rect(self, col: int, row: int) -> tuple[int, int, int, int]:
        """returns the pixel 'rectangle' of the cell."""
        x, y = self.cell_origin(col, row)
        return (x, y, self.cell_size, self.cell_size)

    def cell_center(self, col: float, row: float) -> tuple[int, int]:
        """returns the pixel center of a cell, or of a point between two."""
        x = self.maze_offset_x + col * self.cell_size + self.cell_size // 2
        y = self.maze_offset_y + row * self.cell_size + self.cell_size // 2
        return (round(x), round(y))


class LayoutTool:
    """layout tool class"""

    @staticmethod
    def compute_layout(
        rows: int, cols: int, window_w: int,
        window_h: int, hud_height: int
    ) -> Layout:
        """computing the maze's whole position inside the window"""
        if rows < 1 or cols < 1:
            raise ValueError("the maze must have at least 1 row and 1 col")
        avail_h = window_h - hud_height
        cell_size = max(1, min(window_w // cols, avail_h // rows))
        maze_w = cell_size * cols
        maze_h = cell_size * rows
        maze_offset_x = (window_w - maze_w) // 2
        maze_offset_y = (avail_h - maze_h) // 2
        hud_top = avail_h
        return Layout(
            cell_size, maze_offset_x, maze_offset_y, cols, rows, hud_top)
