"""
Maze Solver — Proyecto 2 IA
Punto de entrada principal.

Uso:
  python main.py                    # Lanza la interfaz gráfica
  python main.py --cli maze.txt     # Modo consola con todos los algoritmos
"""

import argparse
import sys
import os

# Agregar el directorio del script al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_cli(filepath: str):
    """Ejecuta todos los algoritmos en modo consola."""
    from maze import Maze
    from algorithms import run_algorithm

    print(f"\n{'='*70}")
    print(f"  MAZE SOLVER — Proyecto 2 IA")
    print(f"{'='*70}")

    maze = Maze(filepath)
    print(f"\n  Laberinto: {filepath}")
    print(f"  Tamaño:    {maze.rows} × {maze.cols}")
    print(f"  Inicio:    {maze.start}")
    print(f"  Salida:    {maze.end}")
    print(f"\n{'─'*70}")

    combos = [
        ("BFS", "N/A"),
        ("DFS", "N/A"),
        ("Greedy", "Euclidiana"),
        ("Greedy", "Manhattan"),
        ("A*", "Euclidiana"),
        ("A*", "Manhattan"),
    ]

    results = []
    for algo, h_name in combos:
        result = run_algorithm(algo, maze, h_name)
        results.append(result)

    # Tabla de resultados
    print(f"\n  {'Algoritmo':<20} {'Camino':>8} {'Nodos':>8} {'Tiempo(ms)':>12} {'BF':>8}")
    print(f"  {'─'*20} {'─'*8} {'─'*8} {'─'*12} {'─'*8}")

    for r in results:
        algo_name = r.algorithm + (f" ({r.heuristic})" if r.heuristic != "N/A" else "")
        time_ms = r.execution_time * 1000
        print(f"  {algo_name:<20} {r.path_length:>8} {r.nodes_explored:>8} {time_ms:>12.2f} {r.branching_factor:>8.4f}")

    print(f"\n{'='*70}\n")

    # Encontrar óptimo
    optimal = min((r for r in results if r.path_length > 0),
                  key=lambda r: r.path_length, default=None)
    if optimal:
        algo_name = optimal.algorithm + (f" ({optimal.heuristic})" if optimal.heuristic != "N/A" else "")
        print(f"  ✓ Camino más corto: {optimal.path_length} pasos ({algo_name})")
    else:
        print("  ✗ Ningún algoritmo encontró solución.")

    fastest = min((r for r in results if r.path_length > 0),
                  key=lambda r: r.nodes_explored, default=None)
    if fastest:
        algo_name = fastest.algorithm + (f" ({fastest.heuristic})" if fastest.heuristic != "N/A" else "")
        print(f"  ✓ Menos nodos explorados: {fastest.nodes_explored} ({algo_name})")

    print()


def run_gui():
    """Lanza la interfaz gráfica."""
    from gui import MazeSolverGUI
    app = MazeSolverGUI()
    app.run()


def main():
    parser = argparse.ArgumentParser(
        description="Maze Solver — Proyecto 2 IA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py                     Lanza la GUI
  python main.py --cli maze.txt      Ejecuta en consola
        """
    )
    parser.add_argument("--cli", metavar="ARCHIVO",
                       help="Ejecutar en modo consola con el archivo de laberinto")
    args = parser.parse_args()

    if args.cli:
        run_cli(args.cli)
    else:
        run_gui()


if __name__ == "__main__":
    main()
