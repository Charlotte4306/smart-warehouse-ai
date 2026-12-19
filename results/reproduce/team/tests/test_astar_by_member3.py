"""Kiểm thử chéo A* của người 1. Trước khi merge, đặt ASTAR_AGENT_PATH."""
from collections import deque
import os
from pathlib import Path
import unittest

from core.environment import ACTIONS, Config, MAPS, Warehouse
from core.runner import load_agent, run_episode

ROOT = Path(__file__).resolve().parents[2]


def distances(grid, start):
    """BFS độc lập với hàm neighbors và heuristic của A*."""
    queue = deque([start])
    dist = {start: 0}
    while queue:
        r, c = queue.popleft()
        for i, j in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
            if not (0 <= i < len(grid) and 0 <= j < len(grid[i])):
                continue
            if grid[i][j] != '#' and (i, j) not in dist:
                dist[i, j] = dist[r, c] + 1
                queue.append((i, j))
    return dist


class AStarPeerReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = os.getenv('ASTAR_AGENT_PATH')
        path = Path(source) if source else ROOT / 'team/agents/agent1.py'
        cls.agent_cls = load_agent(path)
        if not source and not hasattr(cls.agent_cls, 'astar') and (
            path.read_bytes() == (ROOT / 'agent.py').read_bytes()
        ):
            raise unittest.SkipTest('Agent 1 còn là mẫu. Đặt ASTAR_AGENT_PATH trỏ tới bản của Thu.')

    def test_shortest_valid_paths_to_both_targets(self):
        for name in MAPS:
            env = Warehouse(name)
            agent = self.agent_cls()
            agent.reset(env.reset())
            for target in (env.pickup, env.goal):
                # Lưới hai chiều nên BFS ngược từ đích cho khoảng cách từ mọi ô.
                for start, length in distances(env.grid, target).items():
                    with self.subTest(board=name, start=start, target=target):
                        path = agent.astar(start, target)
                        self.assertEqual(len(path), length + 1)
                        self.assertEqual((path[0], path[-1]), (start, target))
                        for (r, c), (i, j) in zip(path, path[1:]):
                            self.assertEqual(abs(r-i) + abs(c-j), 1)
                            self.assertTrue(0 <= i < env.height and 0 <= j < env.width)
                            self.assertNotEqual(env.grid[i][j], '#')

    def test_unreachable_pickup(self):
        env = Warehouse(grid=['S#PG'])
        agent = self.agent_cls()
        obs = env.reset()
        agent.reset(obs)
        self.assertEqual(agent.astar(env.start, env.pickup), [])
        self.assertIn(agent.act(obs), ACTIONS)

    def test_goal_before_pickup_and_delivery_on_last_step(self):
        env = Warehouse(grid=['SGP'], config=Config(slip_probability=0, max_steps=3))
        agent = self.agent_cls()
        obs = env.reset()
        agent.reset(obs)
        for col, carrying, success in [(1, False, False), (2, True, False), (1, True, True)]:
            obs, _, done, info = env.step(agent.act(obs))
            self.assertEqual(obs['position'], [0, col])
            self.assertEqual(obs['carrying'], carrying)
            self.assertEqual((done, info['success']), (success, success))

    def test_recover_after_sideways_slip(self):
        # Lần trượt đầu đưa robot vào ngõ cụt dưới S.
        env = Warehouse(grid=['S.PG', '.###'], seed=2)
        agent = self.agent_cls()
        obs = env.reset()
        agent.reset(obs)
        action = agent.act(obs)
        self.assertEqual(action, 'RIGHT')
        obs, _, _, _ = env.step(action)
        self.assertEqual(obs['position'], [1, 0])
        self.assertEqual(agent.act(obs), 'UP')

    def test_retry_after_slip_into_boundary(self):
        # Đường duy nhất là RIGHT, DOWN, DOWN. Trượt lên biên vẫn ở S.
        env = Warehouse(grid=['S.', '#P', '#G'], seed=0)
        agent = self.agent_cls()
        obs = env.reset()
        agent.reset(obs)
        action = agent.act(obs)
        self.assertEqual(action, 'RIGHT')
        obs, _, _, _ = env.step(action)
        self.assertEqual(obs['position'], [0, 0])
        self.assertEqual(agent.act(obs), 'RIGHT')

    def test_optimal_delivery_without_slip(self):
        for name in MAPS:
            with self.subTest(board=name):
                env = Warehouse(name)
                via_pickup = distances(env.grid, env.pickup)
                result = run_episode(self.agent_cls, name, slip_probability=0)
                self.assertTrue(result['success'])
                self.assertEqual(result['steps'], via_pickup[env.start] + via_pickup[env.goal])

    def test_delivery_on_reference_seeds(self):
        # Kiểm tra hồi quy trên bộ seed cố định của nhóm.
        for name in MAPS:
            for seed in range(10):
                with self.subTest(board=name, seed=seed):
                    result = run_episode(self.agent_cls, name, seed, slip_probability=0.2)
                    self.assertTrue(result['success'])
                    self.assertLessEqual(result['steps'], 100)
