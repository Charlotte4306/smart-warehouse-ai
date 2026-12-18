"""Independent Agent 2 checks for the Member 1 cross-review."""
import copy
import unittest
from pathlib import Path

from core.environment import ACTIONS, Config, MAPS, Warehouse
from core.runner import load_agent, run_episode
from team.agents.agent2 import Agent

try:
    from team.scripts.evaluate_custom import run_custom
except ImportError:
    run_custom = None

TEAM_DIR = Path(__file__).resolve().parents[1]


def _run_on_custom_grid(agent_cls, map_name, grid, seed=0, slip=0.2, capture=False):
    """Dùng evaluate_custom.run_custom nếu nhánh đã có; tự chạy theo engine gốc nếu chưa merge."""
    if run_custom is not None:
        return run_custom(agent_cls, map_name, grid, seed=seed, slip=slip, capture=capture)

    env = Warehouse(
        grid=grid,
        map_name=map_name,
        seed=seed,
        config=Config(slip_probability=slip, max_steps=100),
    )
    agent = agent_cls()
    obs = env.reset()
    agent.reset(obs)
    trajectory = []
    if capture:
        trajectory.append(
            dict(
                position=obs['position'],
                carrying=obs['carrying'],
                action=None,
                reward=0,
                total_reward=0,
                success=False,
            )
        )
    info = {'success': False}
    while not env.done:
        action = agent.act(obs)
        if action not in ACTIONS:
            raise ValueError(f'Invalid agent action: {action!r}')
        obs, reward, _, info = env.step(action)
        if capture:
            trajectory.append(
                dict(
                    position=obs['position'],
                    carrying=obs['carrying'],
                    action=action,
                    reward=round(reward, 4),
                    total_reward=round(env.total_reward, 4),
                    success=info['success'],
                )
            )
    return dict(
        map=map_name,
        seed=seed,
        slip_probability=slip,
        success=info['success'],
        steps=env.steps,
        total_reward=round(env.total_reward, 3),
        trajectory=trajectory,
    )


class Agent2PeerReviewTests(unittest.TestCase):
    def test_model_consistent_with_engine_one_step(self):
        """Tập trạng thái và quyết định bước cuối của Agent 2 phải khớp kỳ vọng từ engine."""
        env = Warehouse(
            map_name='warehouse_a',
            seed=0,
            config=Config(slip_probability=0.2, max_steps=1),
        )
        obs = env.reset()
        agent = Agent()
        agent.reset(obs)

        self.assertEqual(set(agent.indices), set(env.all_states()))

        delivery_bonus = 100.0
        for state in env.all_states():
            if env.terminal(state):
                continue
            row, col, carrying = state
            probe = dict(obs, position=[row, col], carrying=carrying, steps_remaining=1)
            chosen = agent.act(probe)
            self.assertIn(chosen, ACTIONS)

            scores = {
                action: sum(
                    prob * (reward + (delivery_bonus if terminal else 0.0))
                    for prob, _, reward, terminal in env.transition_outcomes(state, action)
                )
                for action in ACTIONS
            }
            self.assertAlmostEqual(scores[chosen], max(scores.values()), places=9)

    def test_delivers_on_final_step(self):
        """Đang mang hàng cạnh đích G=(7,6) và chỉ còn 1 bước thì phải chọn DOWN để giao hàng."""
        for slip in (0.0, 0.2):
            with self.subTest(slip=slip):
                env = Warehouse(
                    map_name='warehouse_a',
                    seed=0,
                    config=Config(slip_probability=slip, max_steps=1),
                )
                obs = env.reset()
                agent = Agent()
                agent.reset(obs)

                final_obs = dict(obs, position=[6, 6], carrying=True, steps_remaining=1)
                self.assertEqual(agent.act(final_obs), 'DOWN')

    def test_chooses_perpendicular_direction_when_slip_is_one(self):
        """Khi slip=1.0, robot không thể đi thẳng nên phải chọn hướng vuông góc (RIGHT hoặc LEFT)."""
        env = Warehouse(
            map_name='warehouse_a',
            seed=0,
            config=Config(slip_probability=1.0, max_steps=1),
        )
        obs = env.reset()
        agent = Agent()
        agent.reset(obs)

        final_obs = dict(obs, position=[6, 6], carrying=True, steps_remaining=1)
        self.assertIn(agent.act(final_obs), ('RIGHT', 'LEFT'))

    def test_act_preserves_policy_and_indices(self):
        """Gọi act() trong quá trình đánh giá không được làm thay đổi bảng chính sách đã tính."""
        env = Warehouse(grid=['S..P', '....', '.G..'], seed=11)
        obs = env.reset()
        agent = Agent()
        agent.reset(obs)

        initial_indices = copy.deepcopy(agent.indices)
        initial_policy = list(agent.policy)

        while not env.done:
            action = agent.act(obs)
            self.assertIn(action, ACTIONS)
            obs, _, _, info = env.step(action)

        self.assertTrue(info['success'])
        self.assertEqual(agent.indices, initial_indices)
        self.assertEqual(agent.policy, initial_policy)

    def test_reset_discards_states_from_previous_board(self):
        """Gọi reset() trên bản đồ mới phải loại bỏ hoàn toàn trạng thái từ bản đồ cũ."""
        agent = Agent()
        wide = Warehouse(grid=['S..P', '...G'])
        agent.reset(wide.observation())
        self.assertIn((1, 3, True), agent.indices)

        narrow = Warehouse(grid=['S', 'P', 'G'])
        agent.reset(narrow.observation())
        self.assertEqual(set(agent.indices), set(narrow.all_states()))

    def test_official_runner_repeats_stochastic_trace(self):
        """Chạy qua runner chính thức trên cả 3 bản đồ gốc với slip=0.2 phải tái lập giống hệt nhau."""
        agent_cls = load_agent(TEAM_DIR / 'agents' / 'agent2.py')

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
        """Hành lang S -> G -> P -> G: đi qua G lúc chưa có hàng không được dừng sớm."""
        result = _run_on_custom_grid(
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

    def test_generalizes_to_custom_obstacle_board(self):
        """Kiểm tra tổng quát hóa trên bản đồ vật cản 5x5 tự tạo khi slip=0."""
        grid = [
            'S.#..',
            '..#P.',
            '....#',
            '.##..',
            '....G',
        ]
        result = _run_on_custom_grid(Agent, 'custom_5x5', grid, seed=0, slip=0)

        self.assertTrue(result['success'])
        self.assertLessEqual(result['steps'], 100)

    def test_near_timeout_board_is_solvable_without_slip(self):
        """Nếu nhánh đã có bản đồ 10_near_timeout.txt thì Agent 2 phải giải được trong <= 100 bước."""
        path = TEAM_DIR / 'maps' / '10_near_timeout.txt'
        if not path.is_file():
            self.skipTest('Chưa có file team/maps/10_near_timeout.txt trên nhánh hiện tại')

        grid = path.read_text(encoding='utf-8-sig').splitlines()
        result = _run_on_custom_grid(Agent, path.stem, grid, seed=0, slip=0)

        self.assertTrue(result['success'])
        self.assertLessEqual(result['steps'], 100)


if __name__ == '__main__':
    unittest.main()
