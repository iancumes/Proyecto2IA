"""
Módulo de carga y representación del laberinto.

El laberinto se lee desde un archivo .txt donde:
  '0' = camino libre
  '1' = pared
  '2' = punto de partida
  '3' = punto de salida

Jerarquía de movimientos: Arriba, Derecha, Abajo, Izquierda.
"""

from __future__ import annotations
from typing import List, Tuple, Optional
import random


# Direcciones en orden de prioridad: Arriba, Derecha, Abajo, Izquierda
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
DIRECTION_NAMES = ["Arriba", "Derecha", "Abajo", "Izquierda"]
VALID_CELL_VALUES = {"0", "1", "2", "3"}


class Maze:
    """Clase que representa un laberinto cargado desde un archivo de texto."""

    def __init__(self, filepath: str) -> None:
        self.filepath = filepath
        self.grid: List[List[int]] = []
        self.rows: int = 0
        self.cols: int = 0
        self.start: Optional[Tuple[int, int]] = None
        self.end: Optional[Tuple[int, int]] = None
        self._load(filepath)

    def _load(self, filepath: str) -> None:
        """Carga el laberinto desde un archivo de texto."""
        expected_cols: Optional[int] = None

        with open(filepath, "r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, start=1):
                line = line.rstrip("\n\r")
                if not line.strip():
                    continue

                if expected_cols is None:
                    expected_cols = len(line)
                elif len(line) != expected_cols:
                    raise ValueError(
                        f"Fila irregular en la línea {line_number}: "
                        f"se esperaban {expected_cols} columnas y se encontraron {len(line)}."
                    )

                row_idx = len(self.grid)
                row: List[int] = []
                for col_idx, ch in enumerate(line):
                    if ch not in VALID_CELL_VALUES:
                        raise ValueError(
                            f"Carácter inválido '{ch}' en la línea {line_number}, columna {col_idx + 1}."
                        )
                    val = int(ch)
                    row.append(val)
                    if val == 2:
                        if self.start is not None:
                            raise ValueError("Se encontraron múltiples puntos de partida (2).")
                        self.start = (row_idx, col_idx)
                    elif val == 3:
                        if self.end is not None:
                            raise ValueError("Se encontraron múltiples puntos de salida (3).")
                        self.end = (row_idx, col_idx)
                self.grid.append(row)

        self.rows = len(self.grid)
        self.cols = expected_cols or 0

        if self.rows == 0:
            raise ValueError("El laberinto está vacío.")

        if self.start is None:
            raise ValueError("No se encontró un punto de partida (2) en el laberinto.")
        if self.end is None:
            raise ValueError("No se encontró un punto de salida (3) en el laberinto.")

    def is_valid(self, row: int, col: int) -> bool:
        """Verifica si una posición es válida (dentro del grid y no es pared)."""
        return (0 <= row < self.rows and 0 <= col < self.cols
                and self.grid[row][col] != 1)

    def get_neighbors(self, row: int, col: int) -> List[Tuple[int, int]]:
        """
        Retorna los vecinos válidos en el orden de prioridad:
        Arriba, Derecha, Abajo, Izquierda.
        """
        neighbors = []
        for dr, dc in DIRECTIONS:
            nr, nc = row + dr, col + dc
            if self.is_valid(nr, nc):
                neighbors.append((nr, nc))
        return neighbors

    def get_random_start(self) -> Tuple[int, int]:
        """
        Genera un punto de partida aleatorio dentro del laberinto
        (debe ser un camino libre '0' o el start original '2').
        """
        free_cells = []
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] in (0, 2):
                    free_cells.append((r, c))
        if not free_cells:
            raise ValueError("No hay celdas libres disponibles en el laberinto.")
        return random.choice(free_cells)

    def reset_start(self, new_start: Tuple[int, int]) -> None:
        """Cambia el punto de partida del laberinto."""
        self.start = new_start

    def __repr__(self) -> str:
        return f"Maze({self.filepath}, {self.rows}x{self.cols}, start={self.start}, end={self.end})"
