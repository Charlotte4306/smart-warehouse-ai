"""SMART WAREHOUSE AI CHALLENGE — STUDENT SUBMISSION

Submit this file only. You may use ANY AI algorithm or combination of algorithms.
Do not change the public class and method names below.

Interface:
    agent = Agent()
    agent.reset(obs)          # called at the beginning of EVERY evaluation episode
    action = agent.act(obs)   # called each turn; must return one of ACTIONS

Actions: 'UP', 'RIGHT', 'DOWN', 'LEFT'. Standard library is sufficient.
Do not alter core/ or use unknown future random outcomes or evaluation seeds.

Observation keys (documented by core/environment.py):
  grid, position, carrying, pickup, goal, step, steps_remaining,
  slip_probability, rewards, actions, map_name

IMPORTANT: Evaluation creates a NEW Agent for each episode. If you need training,
perform it inside your agent (e.g. in __init__/reset) using permitted information,
without inspecting future random draws or altering evaluation environments.
"""
import random
from time import perf_counter

ACTIONS = ('UP', 'RIGHT', 'DOWN', 'LEFT')
DELTAS = ((-1, 0), (0, 1), (1, 0), (0, -1))


class Agent:
    """Tabular Q-learning, trained on a private simulator for each observation map.

    No search algorithm, Bellman planning, evaluation seeds or engine imports.
    State is (row, column, carrying); the learned policy is stationary.
    """

    TRAINING_EPISODES = 6000
    LEARNING_RATE = 0.15
    DISCOUNT = 0.99
    EPSILON_START = 1.0
    EPSILON_END = 0.05
    TRAINING_SEED = 42

    def __init__(self):
        self.q = {}
        self.training_stats = {}

    def reset(self, obs):
        # Bản đồ và kích thước
        self.grid = tuple(obs["grid"])
        self.height = len(self.grid)
        self.width = len(self.grid[0])

        # Các vị trí quan trọng, đổi sang tuple để dùng làm khóa dictionary
        self.start = tuple(obs["position"])
        self.pickup = tuple(obs["pickup"])
        self.goal = tuple(obs["goal"])

        # Thông số môi trường
        self.slip_probability = obs["slip_probability"]
        self.rewards = dict(obs["rewards"])
        self.max_steps = max(1, int(obs["steps_remaining"]))

        # Nguồn ngẫu nhiên riêng dành cho việc huấn luyện
        self.rng = random.Random(self.TRAINING_SEED)
        self.start_state = (*self.start, bool(obs["carrying"]))

        # Không giữ bảng học từ episode đánh giá trước, không sửa obs.
        self.q = {
            (r, c, cargo): [0.0] * len(ACTIONS)
            for r, row in enumerate(self.grid)
            for c, cell in enumerate(row)
            if cell != "#"
            for cargo in (False, True)
        }
        # Chỉ cache luật di chuyển để mô phỏng nhanh, không giải tối ưu ở đây.
        self._transitions = {
            state: tuple(self._move(state, direction) for direction in ACTIONS)
            for state in self.q
        }
        started = perf_counter()
        self._train()
        self.training_stats["seconds"] = perf_counter() - started

    def act(self, obs):
        """Chỉ khai thác bảng Q; luôn đọc vị trí thực tế sau khi robot trượt."""
        state = (*obs["position"], bool(obs["carrying"]))
        return ACTIONS[self._greedy_action(self.q[state])]

    def _move(self, state, direction):
        """Luật một bước khi đã biết hướng thực tế, khớp engine gốc."""
        row, col, carrying = state
        if carrying and (row, col) == self.goal:
            return state, 0.0, True
        dr, dc = DELTAS[ACTIONS.index(direction)]
        nr, nc = row + dr, col + dc
        hit_wall = (
            not (0 <= nr < self.height and 0 <= nc < self.width)
            or self.grid[nr][nc] == "#"
        )
        if hit_wall:
            nr, nc = row, col
        next_carrying = carrying or (nr, nc) == self.pickup
        delivered = next_carrying and (nr, nc) == self.goal
        reward = self.rewards["step"]
        if hit_wall:
            reward += self.rewards["collision"]
        if not carrying and next_carrying:
            reward += self.rewards["pickup"]
        if delivered:
            reward += self.rewards["delivery"]
        if next_carrying == carrying:
            target = self.goal if carrying else self.pickup
            before = abs(row - target[0]) + abs(col - target[1])
            after = abs(nr - target[0]) + abs(nc - target[1])
            reward += self.rewards["shaping_weight"] * (before - after)
        return (nr, nc, next_carrying), reward, bool(delivered)

    def _sample_transition(self, state, action_index):
        """Bốc hướng bằng RNG huấn luyện riêng; không đọc RNG của engine."""
        roll = self.rng.random()
        p = self.slip_probability
        if roll < 1.0 - p:
            actual = action_index
        elif roll < 1.0 - p / 2.0:
            actual = (action_index - 1) % len(ACTIONS)
        else:
            actual = (action_index + 1) % len(ACTIONS)
        return self._transitions[state][actual]

    @staticmethod
    def _greedy_action(values):
        # Phá hòa cố định khi đánh giá để có thể tái lập.
        return max(range(len(ACTIONS)), key=values.__getitem__)

    def _update_q(self, state, action_index, reward, next_state, delivered, alpha):
        # Giao hàng là terminal: không cộng thêm giá trị tương lai.
        target = reward
        if not delivered:
            target += self.DISCOUNT * max(self.q[next_state])
        values = self.q[state]
        values[action_index] += alpha * (target - values[action_index])

    def _train(self):
        steps = successes = 0
        visits = {state: [0] * len(ACTIONS) for state in self.q}
        epsilon = self.EPSILON_START
        decay = (self.EPSILON_END / self.EPSILON_START) ** (
            1.0 / max(1, self.TRAINING_EPISODES - 1)
        )
        for _ in range(self.TRAINING_EPISODES):
            state = self.start_state
            for _ in range(self.max_steps):
                if self.rng.random() < epsilon:
                    action = self.rng.randrange(len(ACTIONS))
                else:
                    # Phá hòa ngẫu nhiên khi học để tránh thiên lệch về UP.
                    values = self.q[state]
                    best = max(values)
                    action = self.rng.choice([
                        i for i, value in enumerate(values) if value == best
                    ])
                ns, reward, delivered = self._sample_transition(state, action)
                visits[state][action] += 1
                alpha = self.LEARNING_RATE / (
                    1.0 + visits[state][action] / 1000.0
                )
                self._update_q(state, action, reward, ns, delivered, alpha)
                steps += 1
                state = ns
                if delivered:
                    successes += 1
                    break
            # Hết ngân sách bước chỉ cắt rollout; không coi là giao hàng.
            # Q vẫn bootstrap để học chính sách chiết khấu, không phụ thuộc thời gian.
            epsilon = max(self.EPSILON_END, epsilon * decay)
        self.training_stats = {
            "episodes": self.TRAINING_EPISODES,
            "steps": steps,
            "successful_episodes": successes,
            "final_epsilon": epsilon,
            "seed": self.TRAINING_SEED,
        }
