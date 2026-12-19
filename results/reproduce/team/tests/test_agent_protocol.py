"""Check the submission through the official loader without editing agent.py."""
import unittest
from pathlib import Path
from unittest.mock import patch

import agent
from core.environment import ACTIONS, Config, Warehouse
from core.runner import load_agent, run_episode
from team.agents import agent1, agent2, agent3


class SubmissionTests(unittest.TestCase):
    def test_default_submission_delivers(self):
        cls = load_agent(Path(__file__).resolve().parents[2] / 'agent.py')
        result = run_episode(cls, 'warehouse_a', seed=0, slip_probability=0)
        self.assertTrue(result['success'])
        self.assertTrue(result['trajectory'][-1]['carrying'])
        self.assertLessEqual(result['steps'], 100)

    def test_integrated_models_match_individual_agents(self):
        for mode, module in [('ASTAR', agent1), ('MDP', agent2), ('QLEARNING', agent3)]:
            with self.subTest(mode=mode), patch.object(agent, 'ALGORITHM', mode):
                wrapper, standalone = agent.Agent(), module.Agent()
                for grid in (['S..P', '.#..', '..G.'], ['SGP']):
                    env = Warehouse(grid=grid, seed=3, config=Config(slip_probability=0.2))
                    obs = env.reset()
                    wrapper.reset(obs)
                    standalone.reset(obs)
                    if mode == 'QLEARNING':
                        self.assertEqual(wrapper.model.q, standalone.q)
                    if mode == 'MDP':
                        self.assertEqual(wrapper.model.indices, standalone.indices)
                        self.assertEqual(wrapper.model.policy, standalone.policy)
                    while not env.done:
                        action = wrapper.act(obs)
                        self.assertIn(action, ACTIONS)
                        self.assertEqual(action, standalone.act(obs))
                        obs, _, _, info = env.step(action)
                    self.assertTrue(info['success'])
