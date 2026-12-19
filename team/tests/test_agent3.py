"""Agent 3 implementation tests; not a peer-review sign-off."""
import copy
from pathlib import Path
import random
import unittest

from core.environment import ACTIONS, Config, MAPS, Warehouse
from core.runner import load_agent, run_episode
from team.agents.agent3 import Agent


class UntrainedAgent(Agent):
    TRAINING_EPISODES = 0


class ShortTrainingAgent(Agent):
    TRAINING_EPISODES = 200


class FixedRandom:
    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


class Agent3Tests(unittest.TestCase):
    def test_simulated_moves_match_engine_exhaustively(self):
        configs = [Config(), Config(step_penalty=-0.2, collision_penalty=-0.7,
                                   pickup_reward=3, delivery_reward=15,
                                   shaping_weight=0.3)]
        for name in MAPS:
            for config in configs:
                env = Warehouse(name, config=config)
                agent = UntrainedAgent()
                agent.reset(env.observation())
                for state in env.all_states():
                    for action in ACTIONS:
                        ns, reward, delivered = agent._move(state, action)
                        if env.terminal(state):
                            self.assertEqual((ns, reward, delivered), (state, 0, True))
                        else:
                            expected_state, expected_reward = env.move(state, action)
                            self.assertEqual(ns, expected_state)
                            self.assertAlmostEqual(reward, expected_reward)
                            self.assertEqual(delivered, env.terminal(expected_state))

    def test_slip_distribution_matches_engine_including_merged_collisions(self):
        for p in (0.0, 0.2, 0.4, 1.0):
            env = Warehouse(config=Config(slip_probability=p))
            agent = UntrainedAgent()
            agent.reset(env.observation())
            branches = [(1 - p, (1 - p) / 2),
                        (p / 2, 1 - p + p / 4),
                        (p / 2, 1 - p / 4)]
            for state in env.all_states():
                for action_index, action in enumerate(ACTIONS):
                    actual = {}
                    for probability, roll in branches:
                        if probability == 0:
                            continue
                        agent.rng = FixedRandom(roll)
                        outcome = agent._sample_transition(state, action_index)
                        actual[outcome] = actual.get(outcome, 0) + probability
                    expected = {(ns, r, done): prob for prob, ns, r, done
                                in env.transition_outcomes(state, action)}
                    self.assertEqual(actual.keys(), expected.keys())
                    for outcome in expected:
                        self.assertAlmostEqual(actual[outcome], expected[outcome])

    def test_exploring_starts_and_training_only_bonus(self):
        samples = []

        class Probe(Agent):
            TRAINING_EPISODES = 128

            def _update_q(self, state, action_index, reward, next_state, delivered, alpha):
                samples.append((state, action_index, reward, delivered))
                super()._update_q(state, action_index, reward, next_state, delivered, alpha)

        env = Warehouse(grid=['SPG'], config=Config(slip_probability=0, max_steps=1))
        agent = Probe()
        agent.reset(env.observation())
        self.assertEqual(len(samples), agent.TRAINING_EPISODES)
        self.assertTrue(any(s[2] for s, *_ in samples))
        self.assertTrue(any(end for *_, end in samples))
        for i, (state, action, reward, delivered) in enumerate(samples):
            if i % 2 == 0:
                self.assertEqual(state, env.state)
            self.assertFalse(env.terminal(state))
            self.assertNotEqual(state, (*env.pickup, False))
            ns, actual = env.move(state, ACTIONS[action])
            self.assertEqual(delivered, env.terminal(ns))
            self.assertAlmostEqual(reward, actual + (agent.DELIVERY_BONUS if delivered else 0))

    def test_terminal_update_does_not_bootstrap(self):
        env = Warehouse()
        agent = UntrainedAgent()
        agent.reset(env.observation())
        state = (*env.start, False)
        terminal = (*env.goal, True)
        agent.q[terminal] = [1000.0] * 4
        agent._update_q(state, 0, 10.0, terminal, True, 0.5)
        self.assertEqual(agent.q[state][0], 5.0)

    def test_nonterminal_update_uses_next_state_value(self):
        env = Warehouse()
        agent = UntrainedAgent()
        agent.reset(env.observation())
        state = (*env.start, False)
        next_state = (0, 1, False)
        agent.q[next_state] = [1.0, 2.0, 3.0, 4.0]
        agent._update_q(state, 1, -0.1, next_state, False, 0.5)
        self.assertAlmostEqual(agent.q[state][1], 0.5 * (-0.1 + agent.DISCOUNT * 4))

    def test_reset_reproducible_and_does_not_mutate_observation_or_rng(self):
        env = Warehouse(seed=17)
        obs = env.observation()
        original = copy.deepcopy(obs)
        engine_rng = env.random.getstate()
        global_rng = random.getstate()
        agent = ShortTrainingAgent()
        agent.reset(obs)
        first_q = copy.deepcopy(agent.q)
        agent.reset(obs)
        self.assertEqual(agent.q, first_q)
        self.assertEqual(obs, original)
        self.assertEqual(env.random.getstate(), engine_rng)
        self.assertEqual(random.getstate(), global_rng)

    def test_unseen_rectangular_map_and_actual_position_used(self):
        env = Warehouse(grid=['S.P', '...', '..G', '...'])
        agent = UntrainedAgent()
        obs = env.observation()
        agent.reset(obs)
        agent.q[(1, 1, True)] = [0, 1, 2, 9]
        obs['position'], obs['carrying'] = [1, 1], True
        self.assertEqual(agent.act(obs), 'LEFT')
        self.assertEqual((agent.height, agent.width), (4, 3))

    def test_loads_through_official_protocol_and_completes_without_slip(self):
        cls = load_agent(Path(__file__).resolve().parents[1] / 'agents' / 'agent3.py')
        for name in MAPS:
            output = run_episode(cls, map_name=name, slip_probability=0)
            self.assertTrue(output['success'], name)
            self.assertLessEqual(output['steps'], 100)
            self.assertTrue(output['trajectory'][-1]['carrying'])


if __name__ == '__main__':
    unittest.main()
