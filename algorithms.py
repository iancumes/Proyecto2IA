"""
Módulo de algoritmos de búsqueda para resolver laberintos.

Implementa:
  - BFS (Breadth First Search)
  - DFS (Depth First Search)
  - Greedy Best-First Search
  - A* Search

Heurísticas disponibles:
  - Distancia Euclidiana
  - Distancia de Manhattan
"""

from __future__ import annotations
import math
import time
from collections import deque
from dataclasses import dataclass, field
from typing import (
    Callable, Dict, Generator, List, Optional, Set, Tuple
)
import heapq

from maze import Maze


# ──────────────────────────── Heurísticas ────────────────────────────

def euclidean_distance(a: Tuple[int, int], b: Tuple[int, int]) -> float:
    """Distancia euclidiana entre dos puntos."""
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)


def manhattan_distance(a: Tuple[int, int], b: Tuple[int, int]) -> float:
    """Distancia de Manhattan entre dos puntos."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# ──────────────────────── Resultado de búsqueda ──────────────────────

@dataclass
class SearchResult:
    """Resultado de un algoritmo de búsqueda."""
    algorithm: str
    heuristic: str
    path: List[Tuple[int, int]]
    path_length: int
    nodes_explored: int
    execution_time: float  # en segundos
    branching_factor: float
    explored_order: List[Tuple[int, int]] = field(default_factory=list)


# ────────────────────── Branching factor ─────────────────────────────

def estimate_branching_factor(nodes_explored: int, depth: int,
                               tolerance: float = 1e-6,
                               max_iter: int = 1000) -> float:
    """
    Estima el branching factor efectivo usando búsqueda binaria.
    Resuelve N = 1 + b + b^2 + ... + b^d para b.
    """
    if depth == 0:
        return 0.0
    if nodes_explored <= 1:
        return 1.0

    lo, hi = 1.0, float(nodes_explored)
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        # Calcular la suma geométrica: (b^(d+1) - 1) / (b - 1)
        if abs(mid - 1.0) < tolerance:
            val = float(depth + 1)
        else:
            try:
                val = (mid ** (depth + 1) - 1.0) / (mid - 1.0)
            except OverflowError:
                hi = mid
                continue
            if math.isinf(val) or math.isnan(val):
                hi = mid
                continue
        if abs(val - nodes_explored) < tolerance:
            return round(mid, 4)
        if val < nodes_explored:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2.0, 4)


def _reconstruct_path(
    came_from: Dict[Tuple[int, int], Optional[Tuple[int, int]]],
    current: Tuple[int, int]
) -> List[Tuple[int, int]]:
    """Reconstruye el camino desde el nodo final hasta el inicio."""
    path = [current]
    while came_from.get(current) is not None:
        current = came_from[current]  # type: ignore
        path.append(current)
    path.reverse()
    return path


# ───────────────────────── Algoritmos ────────────────────────────────

def bfs_generator(maze: Maze, start: Optional[Tuple[int, int]] = None
                  ) -> Generator[Tuple[str, Tuple[int, int]], None, Optional[SearchResult]]:
    """
    BFS que genera cada nodo explorado (para visualización en tiempo real).
    Yields ('explored', (r, c)) para cada nodo explorado.
    Al final, retorna un SearchResult.
    """
    start = start or maze.start
    assert start is not None and maze.end is not None

    t0 = time.perf_counter()
    queue = deque([start])
    visited: Set[Tuple[int, int]] = {start}
    came_from: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start: None}
    explored_order: List[Tuple[int, int]] = []
    nodes_explored = 0

    while queue:
        current = queue.popleft()
        nodes_explored += 1
        explored_order.append(current)
        yield ("explored", current)

        if current == maze.end:
            path = _reconstruct_path(came_from, current)
            t1 = time.perf_counter()
            bf = estimate_branching_factor(nodes_explored, len(path) - 1)
            return SearchResult(
                algorithm="BFS",
                heuristic="N/A",
                path=path,
                path_length=len(path) - 1,
                nodes_explored=nodes_explored,
                execution_time=t1 - t0,
                branching_factor=bf,
                explored_order=explored_order,
            )

        for neighbor in maze.get_neighbors(*current):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                queue.append(neighbor)

    t1 = time.perf_counter()
    return SearchResult(
        algorithm="BFS", heuristic="N/A", path=[], path_length=0,
        nodes_explored=nodes_explored, execution_time=t1 - t0,
        branching_factor=0.0, explored_order=explored_order,
    )


def dfs_generator(maze: Maze, start: Optional[Tuple[int, int]] = None
                  ) -> Generator[Tuple[str, Tuple[int, int]], None, Optional[SearchResult]]:
    """DFS con generador para visualización en tiempo real."""
    start = start or maze.start
    assert start is not None and maze.end is not None

    t0 = time.perf_counter()
    visited: Set[Tuple[int, int]] = {start}
    current_path: List[Tuple[int, int]] = [start]
    # Simula el stack de llamadas de un DFS recursivo para que el camino final
    # corresponda exactamente a la rama seguida al encontrar la meta.
    stack = [(start, iter(maze.get_neighbors(*start)), False)]
    explored_order: List[Tuple[int, int]] = []
    nodes_explored = 0

    while stack:
        current, neighbors_iter, expanded = stack[-1]

        if not expanded:
            stack[-1] = (current, neighbors_iter, True)
            nodes_explored += 1
            explored_order.append(current)
            yield ("explored", current)

            if current == maze.end:
                path = list(current_path)
                t1 = time.perf_counter()
                bf = estimate_branching_factor(nodes_explored, len(path) - 1)
                return SearchResult(
                    algorithm="DFS",
                    heuristic="N/A",
                    path=path,
                    path_length=len(path) - 1,
                    nodes_explored=nodes_explored,
                    execution_time=t1 - t0,
                    branching_factor=bf,
                    explored_order=explored_order,
                )

        try:
            neighbor = next(neighbors_iter)
        except StopIteration:
            stack.pop()
            current_path.pop()
            continue

        if neighbor in visited:
            continue

        visited.add(neighbor)
        current_path.append(neighbor)
        stack.append((neighbor, iter(maze.get_neighbors(*neighbor)), False))

    t1 = time.perf_counter()
    return SearchResult(
        algorithm="DFS", heuristic="N/A", path=[], path_length=0,
        nodes_explored=nodes_explored, execution_time=t1 - t0,
        branching_factor=0.0, explored_order=explored_order,
    )


def greedy_generator(
    maze: Maze,
    heuristic_fn: Callable[[Tuple[int, int], Tuple[int, int]], float],
    heuristic_name: str = "Euclidiana",
    start: Optional[Tuple[int, int]] = None,
) -> Generator[Tuple[str, Tuple[int, int]], None, Optional[SearchResult]]:
    """Greedy Best-First Search con generador."""
    start = start or maze.start
    assert start is not None and maze.end is not None

    t0 = time.perf_counter()
    counter = 0  # tie-breaker para heapq
    open_list: list = []
    # (heuristic_val, counter, current, parent)
    heapq.heappush(open_list, (heuristic_fn(start, maze.end), counter, start, None))
    counter += 1
    visited: Set[Tuple[int, int]] = set()
    came_from: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {}
    explored_order: List[Tuple[int, int]] = []
    nodes_explored = 0

    while open_list:
        _, _, current, parent = heapq.heappop(open_list)
        if current in visited:
            continue
        visited.add(current)
        came_from[current] = parent
        nodes_explored += 1
        explored_order.append(current)
        yield ("explored", current)

        if current == maze.end:
            path = _reconstruct_path(came_from, current)
            t1 = time.perf_counter()
            bf = estimate_branching_factor(nodes_explored, len(path) - 1)
            return SearchResult(
                algorithm="Greedy",
                heuristic=heuristic_name,
                path=path,
                path_length=len(path) - 1,
                nodes_explored=nodes_explored,
                execution_time=t1 - t0,
                branching_factor=bf,
                explored_order=explored_order,
            )

        for neighbor in maze.get_neighbors(*current):
            if neighbor not in visited:
                h = heuristic_fn(neighbor, maze.end)
                heapq.heappush(open_list, (h, counter, neighbor, current))
                counter += 1

    t1 = time.perf_counter()
    return SearchResult(
        algorithm="Greedy", heuristic=heuristic_name, path=[], path_length=0,
        nodes_explored=nodes_explored, execution_time=t1 - t0,
        branching_factor=0.0, explored_order=explored_order,
    )


def a_star_generator(
    maze: Maze,
    heuristic_fn: Callable[[Tuple[int, int], Tuple[int, int]], float],
    heuristic_name: str = "Euclidiana",
    start: Optional[Tuple[int, int]] = None,
) -> Generator[Tuple[str, Tuple[int, int]], None, Optional[SearchResult]]:
    """A* Search con generador."""
    start = start or maze.start
    assert start is not None and maze.end is not None

    t0 = time.perf_counter()
    counter = 0
    g_score: Dict[Tuple[int, int], float] = {start: 0.0}
    f_start = heuristic_fn(start, maze.end)
    open_list: list = []
    heapq.heappush(open_list, (f_start, counter, start))
    counter += 1
    visited: Set[Tuple[int, int]] = set()
    came_from: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start: None}
    explored_order: List[Tuple[int, int]] = []
    nodes_explored = 0

    while open_list:
        _, _, current = heapq.heappop(open_list)
        if current in visited:
            continue
        visited.add(current)
        nodes_explored += 1
        explored_order.append(current)
        yield ("explored", current)

        if current == maze.end:
            path = _reconstruct_path(came_from, current)
            t1 = time.perf_counter()
            bf = estimate_branching_factor(nodes_explored, len(path) - 1)
            return SearchResult(
                algorithm="A*",
                heuristic=heuristic_name,
                path=path,
                path_length=len(path) - 1,
                nodes_explored=nodes_explored,
                execution_time=t1 - t0,
                branching_factor=bf,
                explored_order=explored_order,
            )

        current_g = g_score[current]
        for neighbor in maze.get_neighbors(*current):
            tentative_g = current_g + 1.0
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                f = tentative_g + heuristic_fn(neighbor, maze.end)
                came_from[neighbor] = current
                heapq.heappush(open_list, (f, counter, neighbor))
                counter += 1

    t1 = time.perf_counter()
    return SearchResult(
        algorithm="A*", heuristic=heuristic_name, path=[], path_length=0,
        nodes_explored=nodes_explored, execution_time=t1 - t0,
        branching_factor=0.0, explored_order=explored_order,
    )


# ───────────── Funciones de conveniencia (sin generador) ─────────────

def run_algorithm(
    name: str,
    maze: Maze,
    heuristic_name: str = "N/A",
    start: Optional[Tuple[int, int]] = None,
) -> SearchResult:
    """Ejecuta un algoritmo y devuelve el resultado completo (sin animación)."""
    gen = _get_generator(name, maze, heuristic_name, start)
    result = None
    try:
        while True:
            next(gen)
    except StopIteration as e:
        result = e.value
    if result is None:
        result = SearchResult(
            algorithm=name, heuristic=heuristic_name,
            path=[], path_length=0, nodes_explored=0,
            execution_time=0.0, branching_factor=0.0,
        )
    return result


def _get_generator(name: str, maze: Maze, heuristic_name: str,
                   start: Optional[Tuple[int, int]] = None):
    """Retorna el generador apropiado según el nombre del algoritmo."""
    name_upper = name.upper()
    if name_upper == "BFS":
        return bfs_generator(maze, start)
    elif name_upper == "DFS":
        return dfs_generator(maze, start)
    elif name_upper == "GREEDY":
        h_fn = manhattan_distance if "MANHATTAN" in heuristic_name.upper() else euclidean_distance
        return greedy_generator(maze, h_fn, heuristic_name, start)
    elif name_upper == "A*":
        h_fn = manhattan_distance if "MANHATTAN" in heuristic_name.upper() else euclidean_distance
        return a_star_generator(maze, h_fn, heuristic_name, start)
    else:
        raise ValueError(f"Algoritmo desconocido: {name}")
