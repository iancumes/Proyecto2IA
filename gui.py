"""
Interfaz gráfica para el Maze Solver con Pygame.

Características:
  - Visualización del laberinto con celdas coloreadas
  - Animación en tiempo real de la exploración
  - Panel de control con selección de algoritmo y heurística
  - Tabla de resultados comparativos
  - Carga de archivos .txt
  - Simulación con punto de partida aleatorio
"""

from __future__ import annotations
import os
import sys
import time
import threading
from typing import List, Optional, Tuple

import pygame
import pygame.freetype

from maze import Maze
from algorithms import (
    SearchResult,
    bfs_generator, dfs_generator, greedy_generator, a_star_generator,
    euclidean_distance, manhattan_distance, run_algorithm, _get_generator,
)


# ─────────────────────── Paleta de colores ───────────────────────────

class Colors:
    BG = (15, 15, 25)
    PANEL_BG = (22, 22, 38)
    PANEL_BORDER = (55, 55, 85)
    WALL = (30, 30, 50)
    PATH = (55, 55, 75)
    START = (0, 220, 120)
    END = (255, 60, 80)
    EXPLORED = (50, 100, 200)
    EXPLORED_FADE = (35, 65, 130)
    SOLUTION = (255, 215, 0)
    TEXT = (220, 220, 240)
    TEXT_DIM = (140, 140, 170)
    BUTTON = (45, 45, 75)
    BUTTON_HOVER = (65, 65, 100)
    BUTTON_ACTIVE = (80, 120, 220)
    BUTTON_TEXT = (230, 230, 250)
    ACCENT = (80, 120, 220)
    SUCCESS = (0, 200, 100)
    WARNING = (255, 180, 0)
    HEADER_BG = (30, 30, 55)
    TABLE_ROW_ALT = (28, 28, 48)
    GRID_LINE = (40, 40, 60)


# ─────────────────────── Constantes UI ───────────────────────────────

PANEL_WIDTH = 380
MIN_WINDOW_W = 900
MIN_WINDOW_H = 700
FPS = 60
ANIMATION_SPEEDS = [1, 5, 10, 25, 50, 100, 500]
DEFAULT_SPEED_IDX = 4  # 50 nodos por frame


class Button:
    """Botón con hover y estado activo."""

    def __init__(self, x: int, y: int, w: int, h: int, text: str,
                 font: pygame.freetype.Font, callback=None, toggle=False):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.callback = callback
        self.toggle = toggle
        self.active = False
        self.hovered = False
        self.enabled = True

    def draw(self, surface: pygame.Surface):
        if self.active:
            color = Colors.BUTTON_ACTIVE
        elif self.hovered:
            color = Colors.BUTTON_HOVER
        else:
            color = Colors.BUTTON
        if not self.enabled:
            color = (35, 35, 55)

        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        pygame.draw.rect(surface, Colors.PANEL_BORDER, self.rect, 1, border_radius=6)

        text_color = Colors.BUTTON_TEXT if self.enabled else Colors.TEXT_DIM
        text_surf, text_rect = self.font.render(self.text, text_color)
        text_rect.center = self.rect.center
        surface.blit(text_surf, text_rect)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.toggle:
                    self.active = not self.active
                if self.callback:
                    self.callback()
                return True
        return False


class MazeSolverGUI:
    """Aplicación principal del solucionador de laberintos."""

    def __init__(self):
        pygame.init()
        pygame.freetype.init()

        info = pygame.display.Info()
        self.window_w = min(1440, info.current_w - 100)
        self.window_h = min(900, info.current_h - 100)
        self.screen = pygame.display.set_mode(
            (self.window_w, self.window_h), pygame.RESIZABLE
        )
        pygame.display.set_caption("🧩 Maze Solver — Proyecto 2 IA")

        # Fuentes
        self.font_title = pygame.freetype.SysFont("Arial", 22, bold=True)
        self.font_header = pygame.freetype.SysFont("Arial", 16, bold=True)
        self.font_body = pygame.freetype.SysFont("Arial", 14)
        self.font_small = pygame.freetype.SysFont("Arial", 12)
        self.font_tiny = pygame.freetype.SysFont("Arial", 11)

        # Estado
        self.maze: Optional[Maze] = None
        self.cell_size: int = 8
        self.maze_offset_x: int = 0
        self.maze_offset_y: int = 0

        self.explored_cells: set = set()
        self.solution_path: List[Tuple[int, int]] = []
        self.results: List[SearchResult] = []
        self.current_result: Optional[SearchResult] = None

        self.running = True
        self.animating = False
        self.animation_gen = None
        self.speed_idx = DEFAULT_SPEED_IDX
        self.nodes_per_frame = ANIMATION_SPEEDS[self.speed_idx]

        self.selected_algo = "BFS"
        self.selected_heuristic = "Euclidiana"

        # Botones
        self.buttons: List[Button] = []
        self.algo_buttons: List[Button] = []
        self.heuristic_buttons: List[Button] = []
        self._create_buttons()

        # Scroll de resultados
        self.results_scroll = 0

        # Encontrar y cargar laberintos disponibles
        self.available_mazes = self._find_available_mazes()
        self.current_maze_idx = 0
        if self.available_mazes:
            self._load_current_maze_by_idx()

    def _find_available_mazes(self) -> List[str]:
        """Encuentra todos los archivos .txt válidos como laberintos en el directorio."""
        script_dir = os.path.dirname(os.path.abspath(__file__))
        files = [f for f in os.listdir(script_dir) if f.endswith(".txt")]
        valid = []
        for f in files:
            path = os.path.join(script_dir, f)
            try:
                # Intenta cargar para verificar si es válido
                Maze(path)
                valid.append(f)
            except Exception:
                pass
        valid.sort()
        return valid

    def _prev_maze(self):
        if not self.available_mazes: return
        self.current_maze_idx = (self.current_maze_idx - 1) % len(self.available_mazes)
        self._load_current_maze_by_idx()

    def _next_maze(self):
        if not self.available_mazes: return
        self.current_maze_idx = (self.current_maze_idx + 1) % len(self.available_mazes)
        self._load_current_maze_by_idx()

    def _load_current_maze_by_idx(self):
        if not self.available_mazes: return
        filename = self.available_mazes[self.current_maze_idx]
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self._load_maze(os.path.join(script_dir, filename))

    def _create_buttons(self):
        """Crea los botones del panel de control."""
        self.buttons.clear()
        self.algo_buttons.clear()
        self.heuristic_buttons.clear()

        px = self.window_w - PANEL_WIDTH + 15
        btn_w = (PANEL_WIDTH - 45) // 2
        btn_h = 34

        # Algoritmos
        algos = ["BFS", "DFS", "Greedy", "A*"]
        y = 85
        for i, algo in enumerate(algos):
            col = i % 2
            row = i // 2
            bx = px + col * (btn_w + 10)
            by = y + row * (btn_h + 8)
            btn = Button(bx, by, btn_w, btn_h, algo, self.font_body,
                        callback=lambda a=algo: self._select_algo(a))
            btn.active = (algo == self.selected_algo)
            self.algo_buttons.append(btn)
            self.buttons.append(btn)

        # Heurísticas
        y = 175
        heuristics = ["Euclidiana", "Manhattan"]
        for i, h in enumerate(heuristics):
            bx = px + i * (btn_w + 10)
            btn = Button(bx, y, btn_w, btn_h, h, self.font_body,
                        callback=lambda h_name=h: self._select_heuristic(h_name))
            btn.active = (h == self.selected_heuristic)
            self.heuristic_buttons.append(btn)
            self.buttons.append(btn)

        # Botones de acción
        y = 230
        action_w = (PANEL_WIDTH - 45) // 2

        self.btn_solve = Button(px, y, action_w, 40, "Ejecutar", self.font_header,
                               callback=self._start_solve)
        self.buttons.append(self.btn_solve)

        self.btn_reset = Button(px + action_w + 10, y, action_w, 40, "Limpiar", self.font_header,
                               callback=self._reset)
        self.buttons.append(self.btn_reset)

        y += 50
        self.btn_solve_all = Button(px, y, PANEL_WIDTH - 30, 36, "Resolver (Todos)",
                                    self.font_body, callback=self._solve_all)
        self.buttons.append(self.btn_solve_all)

        y += 44
        self.btn_random = Button(px, y, action_w, 34, "Inicio Random",
                                 self.font_body, callback=self._random_start)
        self.buttons.append(self.btn_random)

        self.btn_load = Button(px + action_w + 10, y, action_w, 34, "Recargar Lista",
                              self.font_body, callback=self._reload_maze_list)
        self.buttons.append(self.btn_load)

        # Selección de laberinto rápida
        y += 44
        self.btn_prev_maze = Button(px, y, 40, 30, "<", self.font_body, callback=self._prev_maze)
        self.buttons.append(self.btn_prev_maze)

        self.btn_next_maze = Button(px + PANEL_WIDTH - 55, y, 40, 30, ">", self.font_body, callback=self._next_maze)
        self.buttons.append(self.btn_next_maze)

        # Velocidad
        y += 44
        speed_w = 40
        self.btn_speed_down = Button(px, y, speed_w, 30, "<", self.font_body,
                                     callback=self._speed_down)
        self.buttons.append(self.btn_speed_down)

        self.btn_speed_up = Button(px + PANEL_WIDTH - 55, y, speed_w, 30, ">",
                                   self.font_body, callback=self._speed_up)
        self.buttons.append(self.btn_speed_up)

    def _select_algo(self, algo: str):
        self.selected_algo = algo
        for btn in self.algo_buttons:
            btn.active = (btn.text == algo)

    def _select_heuristic(self, h: str):
        self.selected_heuristic = h
        for btn in self.heuristic_buttons:
            btn.active = (btn.text == h)

    def _load_maze(self, filepath: str):
        try:
            self.maze = Maze(filepath)
            self._reset(clear_results=True)
            self._calculate_cell_size()
        except Exception as e:
            print(f"Error cargando laberinto: {e}")

    def _calculate_cell_size(self):
        if not self.maze:
            return
        maze_area_w = self.window_w - PANEL_WIDTH - 40
        maze_area_h = self.window_h - 40
        cell_w = max(1, maze_area_w // self.maze.cols)
        cell_h = max(1, maze_area_h // self.maze.rows)
        self.cell_size = min(cell_w, cell_h)
        total_w = self.maze.cols * self.cell_size
        total_h = self.maze.rows * self.cell_size
        self.maze_offset_x = (maze_area_w - total_w) // 2 + 20
        self.maze_offset_y = (maze_area_h - total_h) // 2 + 20

    def _reset(self, clear_results: bool = False):
        self.explored_cells.clear()
        self.solution_path.clear()
        self.current_result = None
        self.animating = False
        self.animation_gen = None
        if clear_results:
            self.results.clear()

    def _start_solve(self):
        if not self.maze or self.animating:
            return
        self._reset()
        algo = self.selected_algo
        h_name = self.selected_heuristic

        if algo in ("BFS", "DFS"):
            h_name_display = "N/A"
        else:
            h_name_display = h_name

        if algo == "BFS":
            self.animation_gen = bfs_generator(self.maze)
        elif algo == "DFS":
            self.animation_gen = dfs_generator(self.maze)
        elif algo == "Greedy":
            h_fn = manhattan_distance if "Manhattan" in h_name else euclidean_distance
            self.animation_gen = greedy_generator(self.maze, h_fn, h_name)
        elif algo == "A*":
            h_fn = manhattan_distance if "Manhattan" in h_name else euclidean_distance
            self.animation_gen = a_star_generator(self.maze, h_fn, h_name)

        self.animating = True

    def _solve_all(self):
        """Ejecuta todos los algoritmos y muestra resultados comparativos."""
        if not self.maze or self.animating:
            return
        self._reset(clear_results=True)

        combos = [
            ("BFS", "N/A"),
            ("DFS", "N/A"),
            ("Greedy", "Euclidiana"),
            ("Greedy", "Manhattan"),
            ("A*", "Euclidiana"),
            ("A*", "Manhattan"),
        ]

        for algo, h_name in combos:
            result = run_algorithm(algo, self.maze, h_name)
            self.results.append(result)

        # Mostrar el resultado del último algoritmo
        if self.results:
            last = self.results[-1]
            self.explored_cells = set(last.explored_order)
            self.solution_path = last.path
            self.current_result = last

    def _random_start(self):
        if not self.maze:
            return
        new_start = self.maze.get_random_start()
        self.maze.reset_start(new_start)
        self._reset(clear_results=True)

    def _reload_maze_list(self):
        """Vuelve a leer el directorio para ver si hay laberintos nuevos."""
        self.available_mazes = self._find_available_mazes()
        if self.available_mazes:
            if getattr(self, "current_maze_idx", 0) >= len(self.available_mazes):
                self.current_maze_idx = 0
            self._load_current_maze_by_idx()

    def _speed_down(self):
        if self.speed_idx > 0:
            self.speed_idx -= 1
            self.nodes_per_frame = ANIMATION_SPEEDS[self.speed_idx]

    def _speed_up(self):
        if self.speed_idx < len(ANIMATION_SPEEDS) - 1:
            self.speed_idx += 1
            self.nodes_per_frame = ANIMATION_SPEEDS[self.speed_idx]

    def _update_animation(self):
        """Avanza la animación procesando varios nodos por frame."""
        if not self.animating or not self.animation_gen:
            return

        for _ in range(self.nodes_per_frame):
            try:
                event_type, cell = next(self.animation_gen)
                if event_type == "explored":
                    self.explored_cells.add(cell)
            except StopIteration as e:
                self.animating = False
                result = e.value
                if result:
                    self.current_result = result
                    self.solution_path = result.path
                    # Agregar a resultados
                    self.results.append(result)
                self.animation_gen = None
                break

    # ──────────────────── Dibujo ────────────────────────────

    def _draw_maze(self, surface: pygame.Surface):
        """Dibuja el laberinto con todos sus estados."""
        if not self.maze:
            # Mensaje de bienvenida
            text_surf, text_rect = self.font_title.render(
                "Cargue un laberinto para comenzar", Colors.TEXT_DIM
            )
            maze_area_w = self.window_w - PANEL_WIDTH
            text_rect.center = (maze_area_w // 2, self.window_h // 2)
            surface.blit(text_surf, text_rect)
            return

        cs = self.cell_size
        ox, oy = self.maze_offset_x, self.maze_offset_y
        solution_set = set(self.solution_path)

        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                x = ox + c * cs
                y = oy + r * cs
                cell = (r, c)
                val = self.maze.grid[r][c]

                # Determinar color
                if cell == self.maze.start:
                    color = Colors.START
                elif cell == self.maze.end:
                    color = Colors.END
                elif cell in solution_set:
                    color = Colors.SOLUTION
                elif cell in self.explored_cells:
                    color = Colors.EXPLORED
                elif val == 1:
                    color = Colors.WALL
                else:
                    color = Colors.PATH

                if cs > 2:
                    pygame.draw.rect(surface, color, (x, y, cs - 1, cs - 1))
                else:
                    pygame.draw.rect(surface, color, (x, y, cs, cs))

    def _draw_panel(self, surface: pygame.Surface):
        """Dibuja el panel de control con botones y resultados."""
        px = self.window_w - PANEL_WIDTH
        panel_rect = pygame.Rect(px, 0, PANEL_WIDTH, self.window_h)
        pygame.draw.rect(surface, Colors.PANEL_BG, panel_rect)
        pygame.draw.line(surface, Colors.PANEL_BORDER, (px, 0), (px, self.window_h), 2)

        # Título
        title_surf, title_rect = self.font_title.render("Maze Solver", Colors.ACCENT)
        title_rect.topleft = (px + 15, 15)
        surface.blit(title_surf, title_rect)

        subtitle_surf, _ = self.font_small.render("Proyecto 2 — IA", Colors.TEXT_DIM)
        surface.blit(subtitle_surf, (px + 15, 42))

        # Labels
        algo_label, _ = self.font_header.render("Algoritmo", Colors.TEXT)
        surface.blit(algo_label, (px + 15, 65))

        h_label, _ = self.font_header.render("Heurística", Colors.TEXT)
        surface.blit(h_label, (px + 15, 157))

        # Archivo actual
        if hasattr(self, 'btn_prev_maze'):
            maze_y = self.btn_prev_maze.rect.y
            if getattr(self, 'available_mazes', []):
                current_name = self.available_mazes[self.current_maze_idx]
                if len(current_name) > 25:
                    current_name = current_name[:22] + "..."
            else:
                current_name = "Ninguno"
            mt_surf, mt_rect = self.font_small.render(current_name, Colors.TEXT)
            mt_rect.center = (px + PANEL_WIDTH // 2, maze_y + 15)
            surface.blit(mt_surf, mt_rect)

        # Velocidad
        speed_y = self.btn_speed_down.rect.y
        speed_text = f"Velocidad: {ANIMATION_SPEEDS[self.speed_idx]} nodos/frame"
        st_surf, st_rect = self.font_small.render(speed_text, Colors.TEXT)
        st_rect.center = (px + PANEL_WIDTH // 2, speed_y + 15)
        surface.blit(st_surf, st_rect)

        # Dibujar botones
        for btn in self.buttons:
            btn.draw(surface)

        # Animación en progreso
        if self.animating:
            anim_text = f"Explorando... ({len(self.explored_cells)} nodos)"
            at_surf, _ = self.font_body.render(anim_text, Colors.WARNING)
            surface.blit(at_surf, (px + 15, speed_y + 40))

        # Resultado actual
        y = speed_y + 65
        if self.current_result:
            self._draw_current_result(surface, px + 15, y)
            y += 130

        # Tabla de resultados comparativos
        if self.results:
            self._draw_results_table(surface, px + 10, y)

        # Info del laberinto
        if self.maze:
            info_y = self.window_h - 60
            pygame.draw.line(surface, Colors.PANEL_BORDER,
                           (px + 10, info_y - 5), (px + PANEL_WIDTH - 10, info_y - 5))
            info_text = f"Laberinto: {self.maze.rows}×{self.maze.cols}"
            info_surf, _ = self.font_small.render(info_text, Colors.TEXT_DIM)
            surface.blit(info_surf, (px + 15, info_y))
            start_text = f"Inicio: {self.maze.start}  →  Salida: {self.maze.end}"
            start_surf, _ = self.font_tiny.render(start_text, Colors.TEXT_DIM)
            surface.blit(start_surf, (px + 15, info_y + 18))

    def _draw_current_result(self, surface: pygame.Surface, x: int, y: int):
        """Dibuja el resultado actual del algoritmo."""
        r = self.current_result
        if not r:
            return

        # Header
        algo_text = f"{r.algorithm}" + (f" ({r.heuristic})" if r.heuristic != "N/A" else "")
        header_surf, _ = self.font_header.render(algo_text, Colors.ACCENT)
        surface.blit(header_surf, (x, y))
        y += 24

        found = len(r.path) > 0
        status_color = Colors.SUCCESS if found else Colors.END
        status_text = "✓ Solución encontrada" if found else "✗ Sin solución"
        ss, _ = self.font_body.render(status_text, status_color)
        surface.blit(ss, (x, y))
        y += 22

        metrics = [
            ("Largo del camino:", f"{r.path_length}"),
            ("Nodos explorados:", f"{r.nodes_explored}"),
            ("Tiempo:", f"{r.execution_time * 1000:.2f} ms"),
            ("Branching factor:", f"{r.branching_factor:.4f}"),
        ]

        for label, value in metrics:
            ls, _ = self.font_small.render(label, Colors.TEXT_DIM)
            vs, _ = self.font_small.render(value, Colors.TEXT)
            surface.blit(ls, (x, y))
            surface.blit(vs, (x + 140, y))
            y += 18

    def _draw_results_table(self, surface: pygame.Surface, x: int, y: int):
        """Dibuja la tabla comparativa de resultados."""
        table_w = PANEL_WIDTH - 20
        header_h = 24
        row_h = 20

        # Verificar si hay espacio
        available = self.window_h - y - 70
        if available < header_h + row_h:
            return

        # Título
        title_surf, _ = self.font_header.render("Comparación de Resultados", Colors.TEXT)
        surface.blit(title_surf, (x + 5, y))
        y += 26

        # Encabezados
        pygame.draw.rect(surface, Colors.HEADER_BG, (x, y, table_w, header_h))
        headers = ["Algoritmo", "Camino", "Nodos", "Tiempo(ms)", "BF"]
        col_widths = [110, 55, 55, 75, 55]
        cx = x + 4
        for i, h in enumerate(headers):
            hs, _ = self.font_tiny.render(h, Colors.ACCENT)
            surface.blit(hs, (cx, y + 5))
            cx += col_widths[i]
        y += header_h

        # Filas
        max_rows = min(len(self.results), (available - header_h - 26) // row_h)
        for idx in range(max_rows):
            r = self.results[idx]
            row_color = Colors.PANEL_BG if idx % 2 == 0 else Colors.TABLE_ROW_ALT
            pygame.draw.rect(surface, row_color, (x, y, table_w, row_h))

            algo_name = r.algorithm + (f"({r.heuristic[:3]})" if r.heuristic != "N/A" else "")
            values = [
                algo_name,
                str(r.path_length),
                str(r.nodes_explored),
                f"{r.execution_time * 1000:.2f}",
                f"{r.branching_factor:.2f}",
            ]

            cx = x + 4
            for i, v in enumerate(values):
                vs, _ = self.font_tiny.render(v, Colors.TEXT)
                surface.blit(vs, (cx, y + 4))
                cx += col_widths[i]
            y += row_h

    def _draw_legend(self, surface: pygame.Surface):
        """Dibuja la leyenda de colores."""
        legend_items = [
            (Colors.WALL, "Pared"),
            (Colors.PATH, "Camino"),
            (Colors.START, "Inicio"),
            (Colors.END, "Salida"),
            (Colors.EXPLORED, "Explorado"),
            (Colors.SOLUTION, "Solución"),
        ]

        x = 20
        y = self.window_h - 25
        for color, label in legend_items:
            pygame.draw.rect(surface, color, (x, y, 12, 12))
            ls, lr = self.font_tiny.render(label, Colors.TEXT_DIM)
            surface.blit(ls, (x + 16, y))
            x += lr.width + 30

    def run(self):
        """Bucle principal de la aplicación."""
        clock = pygame.time.Clock()

        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.window_w = max(MIN_WINDOW_W, event.w)
                    self.window_h = max(MIN_WINDOW_H, event.h)
                    self.screen = pygame.display.set_mode(
                        (self.window_w, self.window_h), pygame.RESIZABLE
                    )
                    self._create_buttons()
                    self._calculate_cell_size()
                    # Re-set button states
                    for btn in self.algo_buttons:
                        btn.active = (btn.text == self.selected_algo)
                    for btn in self.heuristic_buttons:
                        btn.active = (btn.text == self.selected_heuristic)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_SPACE:
                        self._start_solve()
                    elif event.key == pygame.K_r:
                        self._reset()
                    elif event.key == pygame.K_a:
                        self._solve_all()

                for btn in self.buttons:
                    btn.handle_event(event)

            # Actualizar animación
            self._update_animation()

            # Dibujar
            self.screen.fill(Colors.BG)
            self._draw_maze(self.screen)
            self._draw_panel(self.screen)
            self._draw_legend(self.screen)
            pygame.display.flip()
            clock.tick(FPS)

        pygame.quit()


def main():
    app = MazeSolverGUI()
    app.run()


if __name__ == "__main__":
    main()
