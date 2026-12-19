"""Validate the ten documented layouts independently of the agents."""
import unittest
from collections import deque
from pathlib import Path

from core.environment import Warehouse
from team.scripts.evaluate_custom import read_maps


class MapTests(unittest.TestCase):
    def test_connected_and_solvable_in_budget(self):
        maps = read_maps(Path(__file__).resolve().parents[1] / 'maps')
        self.assertEqual(len(maps), 10)
        for name, grid in maps.items():
            with self.subTest(board=name):
                env = Warehouse(grid=grid)
                # Reverse BFS from P gives both S-P and P-G distances.
                cells = {(i, j) for i, row in enumerate(grid)
                         for j, tile in enumerate(row) if tile != '#'}
                distance = {env.pickup: 0}
                queue = deque([env.pickup])
                while queue:
                    i, j = queue.popleft()
                    for pos in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)):
                        if pos in cells and pos not in distance:
                            distance[pos] = distance[i, j] + 1
                            queue.append(pos)
                self.assertEqual(set(distance), cells)
                self.assertLessEqual(distance[env.start] + distance[env.goal], 100)
