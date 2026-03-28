import tempfile
import unittest
from pathlib import Path

from algorithms import (
    euclidean_distance,
    manhattan_distance,
    run_algorithm,
)
from maze import Maze


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROVIDED_MAZES = [
    PROJECT_ROOT / "Laberinto1.txt",
    PROJECT_ROOT / "Laberinto2.txt",
    PROJECT_ROOT / "Laberinto3.txt",
    PROJECT_ROOT / "test_maze.txt",
]


class MazeTestCase(unittest.TestCase):
    def create_temp_maze(self, content: str) -> str:
        temp = tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt")
        self.addCleanup(lambda: Path(temp.name).unlink(missing_ok=True))
        temp.write(content)
        temp.close()
        return temp.name


class MazeLoadingTests(MazeTestCase):
    def test_blank_lines_do_not_shift_start_or_end_coordinates(self):
        path = self.create_temp_maze("\n210\n003\n")
        maze = Maze(path)

        self.assertEqual(maze.start, (0, 0))
        self.assertEqual(maze.end, (1, 2))
        self.assertEqual(maze.rows, 2)
        self.assertEqual(maze.cols, 3)

    def test_rejects_irregular_rows(self):
        path = self.create_temp_maze("210\n03\n")

        with self.assertRaisesRegex(ValueError, "Fila irregular"):
            Maze(path)

    def test_rejects_multiple_starts(self):
        path = self.create_temp_maze("220\n003\n")

        with self.assertRaisesRegex(ValueError, "múltiples puntos de partida"):
            Maze(path)

    def test_rejects_invalid_characters(self):
        path = self.create_temp_maze("21A\n003\n")

        with self.assertRaisesRegex(ValueError, "Carácter inválido"):
            Maze(path)

    def test_provided_mazes_have_one_start_and_one_end(self):
        for maze_path in PROVIDED_MAZES:
            with self.subTest(maze=maze_path.name):
                maze = Maze(str(maze_path))
                starts = [
                    (r, c)
                    for r, row in enumerate(maze.grid)
                    for c, value in enumerate(row)
                    if value == 2
                ]
                ends = [
                    (r, c)
                    for r, row in enumerate(maze.grid)
                    for c, value in enumerate(row)
                    if value == 3
                ]

                self.assertEqual(starts, [maze.start])
                self.assertEqual(ends, [maze.end])


class AlgorithmTests(MazeTestCase):
    def test_dfs_respects_priority_order_on_reference_case(self):
        path = self.create_temp_maze("2100\n0003\n")
        maze = Maze(path)

        result = run_algorithm("DFS", maze)

        self.assertEqual(
            result.explored_order,
            [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2), (0, 3), (1, 3)],
        )
        self.assertEqual(
            result.path,
            [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2), (0, 3), (1, 3)],
        )

    def test_bfs_and_astar_keep_the_shortest_path(self):
        path = self.create_temp_maze("2000\n1110\n0003\n")
        maze = Maze(path)

        bfs = run_algorithm("BFS", maze)
        astar_euclidean = run_algorithm("A*", maze, "Euclidiana")
        astar_manhattan = run_algorithm("A*", maze, "Manhattan")

        self.assertEqual(bfs.path_length, 5)
        self.assertEqual(astar_euclidean.path_length, bfs.path_length)
        self.assertEqual(astar_manhattan.path_length, bfs.path_length)

    def test_all_algorithms_solve_the_provided_mazes(self):
        combos = [
            ("BFS", "N/A"),
            ("DFS", "N/A"),
            ("Greedy", "Euclidiana"),
            ("Greedy", "Manhattan"),
            ("A*", "Euclidiana"),
            ("A*", "Manhattan"),
        ]

        for maze_path in PROVIDED_MAZES:
            maze = Maze(str(maze_path))
            for algorithm, heuristic in combos:
                with self.subTest(maze=maze_path.name, algorithm=algorithm, heuristic=heuristic):
                    result = run_algorithm(algorithm, maze, heuristic)
                    self.assertTrue(result.path)
                    self.assertEqual(result.path[0], maze.start)
                    self.assertEqual(result.path[-1], maze.end)

    def test_heuristics_match_expected_distances(self):
        start = (1, 1)
        end = (4, 5)

        self.assertEqual(manhattan_distance(start, end), 7)
        self.assertAlmostEqual(euclidean_distance(start, end), 5.0)


if __name__ == "__main__":
    unittest.main()
