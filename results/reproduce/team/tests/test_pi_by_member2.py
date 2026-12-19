"""Independent Agent 3 checks for the Member 2 cross-review."""
import copy
import unittest
from pathlib import Path

from core.environment import ACTIONS, Config, MAPS, Warehouse
from core.runner import load_agent, run_episode
from team.agents.agent3 import Agent
from team.scripts.evaluate_custom import run_custom

TEAM_DIR = Path(__file__).resolve().parents[1]


class Agent3PeerReviewTests(unittest.TestCase):
    def test_training_rollouts_respect_one_step_budget(self):
        class OneStepAgent(Agent):
            TRAINING_EPISODES = 16

        env = Warehouse(
            grid=['SPG'],
            config=Config(slip_probability=0, max_steps=1),
        )
        agent = OneStepAgent()
        agent.reset(env.observation())

        self.assertEqual(agent.training_stats['episodes'], 16)
        self.assertEqual(agent.training_stats['steps'], 16)
        # Exploring Starts có thể giao trong một bước từ gần G.
        # Khi đánh giá từ S, một bước vẫn không đủ để giao trên SPG.
        _, _, done, info = env.step(agent.act(env.observation()))
        self.assertTrue(done)
        self.assertTrue(info['timeout'])
        self.assertFalse(info['success'])

    def test_act_preserves_q_and_training_rng(self):
        env = Warehouse(grid=['S..P', '....', '.G..'], seed=11)
        obs = env.reset()
        agent = Agent()
        agent.reset(obs)

        initial_q = copy.deepcopy(agent.q)
        initial_rng = agent.rng.getstate()
        initial_stats = dict(agent.training_stats)

        while not env.done:
            action = agent.act(obs)
            self.assertIn(action, ACTIONS)
            obs, _, _, info = env.step(action)

        self.assertTrue(info['success'])
        self.assertEqual(agent.q, initial_q)
        self.assertEqual(agent.rng.getstate(), initial_rng)
        self.assertEqual(agent.training_stats, initial_stats)

    def test_reset_discards_states_from_previous_board(self):
        agent = Agent()
        wide = Warehouse(grid=['S..P', '...G'])
        agent.reset(wide.observation())
        self.assertIn((1, 3, True), agent.q)

        narrow = Warehouse(grid=['S', 'P', 'G'])
        agent.reset(narrow.observation())
        self.assertEqual(set(agent.q), set(narrow.all_states()))

    def test_official_runner_repeats_stochastic_trace(self):
        agent_cls = load_agent(TEAM_DIR / 'agents' / 'agent3.py')

        for map_name in MAPS:
            with self.subTest(map_name=map_name):
                params = dict(
                    map_name=map_name,
                    seed=0,
                    slip_probability=0.2,
                )
                first = run_episode(agent_cls, **params)
                self.assertTrue(first['success'])
                self.assertEqual(first, run_episode(agent_cls, **params))

    def test_passing_goal_without_cargo_does_not_end_episode(self):
        # The corridor forces S -> G -> P -> G.
        result = run_custom(
            Agent, 'goal_before_pickup', ['SGP'], slip=0, capture=True
        )

        self.assertTrue(result['success'])
        self.assertEqual(result['steps'], 3)
        self.assertEqual(
            [
                (frame['position'], frame['carrying'], frame['success'])
                for frame in result['trajectory']
            ],
            [
                ([0, 0], False, False),
                ([0, 1], False, False),
                ([0, 2], True, False),
                ([0, 1], True, True),
            ],
        )

    def test_near_timeout_board_is_solvable_without_slip(self):
        path = TEAM_DIR / 'maps' / '10_near_timeout.txt'
        grid = path.read_text(encoding='utf-8-sig').splitlines()

        result = run_custom(Agent, path.stem, grid, seed=0, slip=0)

        self.assertTrue(result['success'])
        self.assertLessEqual(result['steps'], 100)