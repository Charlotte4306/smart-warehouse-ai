"""Smart Warehouse AI: three independent policies, one evaluation interface.

Change ALGORITHM before starting the evaluator or web server.
Only the selected policy is initialized and run in each episode.
"""
import heapq
import random
from time import perf_counter
from typing import Any, Dict, List, Optional, Tuple

ALGORITHM = "MDP"  # "ASTAR", "MDP", "QLEARNING"

ACTIONS: Tuple[str, ...] = ("UP", "RIGHT", "DOWN", "LEFT")

DELTAS: Dict[str, Tuple[int, int]] = {
    "UP": (-1, 0),
    "RIGHT": (0, 1),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
}

DELTA_TO_ACTION: Dict[Tuple[int, int], str] = {
    delta: action for action, delta in DELTAS.items()
}

Coord = Tuple[int, int]


class AStarAgent:
    """Tác tử baseline sử dụng A* kết hợp lập lại kế hoạch (online replanning) khi trượt."""

    def __init__(self) -> None:
        self.grid: Tuple[str, ...] = ()
        self.height: int = 0
        self.width: int = 0
        self.pickup: Coord = (0, 0)
        self.goal: Coord = (0, 0)

        # Trạng thái kế hoạch hiện tại
        self.current_target: Optional[Coord] = None
        self.current_path: List[Coord] = []
        self.path_index: int = 0
        self.replan_count: int = 0

    def reset(self, obs: Dict[str, Any]) -> None:
        """Khởi tạo bản đồ đầu mỗi episode và lập kế hoạch ban đầu bằng A*."""
        self.grid = tuple(obs["grid"])
        self.height = len(self.grid)
        self.width = len(self.grid[0]) if self.height > 0 else 0

        if "pickup" in obs and obs["pickup"] is not None:
            self.pickup = (int(obs["pickup"][0]), int(obs["pickup"][1]))
        else:
            self.pickup = self._find_cell("P")

        if "goal" in obs and obs["goal"] is not None:
            self.goal = (int(obs["goal"][0]), int(obs["goal"][1]))
        else:
            self.goal = self._find_cell("G")

        self.current_target = None
        self.current_path = []
        self.path_index = 0
        self.replan_count = 0

        if "position" in obs and obs["position"] is not None:
            pos: Coord = (int(obs["position"][0]), int(obs["position"][1]))
            carrying = bool(obs.get("carrying", False))
            target = self.goal if carrying else self.pickup
            self._plan_path(pos, target, count_as_replan=False)

    def act(self, obs: Dict[str, Any]) -> str:
        """
        Chọn hành động tiếp theo theo kế hoạch A*.
        Tự động lập lại kế hoạch nếu robot bị trượt lệch đường hoặc đổi mục tiêu.
        """
        if not self.grid:
            self.reset(obs)

        pos: Coord = (int(obs["position"][0]), int(obs["position"][1]))
        carrying = bool(obs.get("carrying", False))
        target = self.goal if carrying else self.pickup

        # Kiểm tra xem có cần lập lại kế hoạch hay không:
        # 1. Đổi mục tiêu (vừa nhận hàng tại P -> chuyển sang đi tới G)
        # 2. Chưa có đường đi hoặc đã hết đường đi hiện tại
        # 3. Robot bị trượt hoặc va tường nên vị trí thực tế khác ô dự kiến
        need_replan = (
            target != self.current_target
            or not self.current_path
            or self.path_index >= len(self.current_path)
            or self.current_path[self.path_index] != pos
        )

        if need_replan:
            self._plan_path(pos, target, count_as_replan=True)

        # Nếu đã đứng ở đích hoặc không tìm được đường hợp lệ
        if len(self.current_path) < 2 or self.path_index + 1 >= len(self.current_path):
            return self._fallback_action(pos)

        next_pos = self.current_path[self.path_index + 1]
        self.path_index += 1

        delta = (next_pos[0] - pos[0], next_pos[1] - pos[1])
        return DELTA_TO_ACTION.get(delta, self._fallback_action(pos))

    # ------------------------------------------------------------------
    # Thuật toán tìm đường A* và các hàm hỗ trợ
    # ------------------------------------------------------------------

    @staticmethod
    def manhattan(a: Coord, b: Coord) -> int:
        """Heuristic khoảng cách Manhattan giữa hai ô trên lưới."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def is_walkable(self, r: int, c: int) -> bool:
        """Kiểm tra ô (r, c) nằm trong bản đồ và không phải vật cản '#'."""
        return 0 <= r < self.height and 0 <= c < self.width and self.grid[r][c] != "#"

    def neighbors(self, pos: Coord) -> List[Coord]:
        """Trả về danh sách các ô kề hợp lệ theo thứ tự UP, RIGHT, DOWN, LEFT."""
        r, c = pos
        result: List[Coord] = []
        for action in ACTIONS:
            dr, dc = DELTAS[action]
            nr, nc = r + dr, c + dc
            if self.is_walkable(nr, nc):
                result.append((nr, nc))
        return result

    def astar(self, start: Coord, goal: Coord) -> List[Coord]:
        """
        Tìm đường đi ngắn nhất từ `start` đến `goal` bằng thuật toán A*.
        Trả về danh sách tọa độ [start, ..., goal], hoặc [] nếu không có đường.
        """
        if start == goal:
            return [start]

        # Hàng đợi ưu tiên lưu (f_score, h_score, tie_breaker, coord)
        # Ưu tiên h nhỏ hơn khi f bằng nhau để mở rộng ít nút hơn
        open_heap: List[Tuple[int, int, int, Coord]] = []
        start_h = self.manhattan(start, goal)
        counter = 0
        heapq.heappush(open_heap, (start_h, start_h, counter, start))

        came_from: Dict[Coord, Coord] = {}
        g_score: Dict[Coord, int] = {start: 0}
        closed = set()

        while open_heap:
            _, _, _, current = heapq.heappop(open_heap)
            if current in closed:
                continue

            if current == goal:
                return self._reconstruct_path(came_from, current)

            closed.add(current)
            curr_g = g_score[current]

            for nxt in self.neighbors(current):
                if nxt in closed:
                    continue
                tentative_g = curr_g + 1
                if tentative_g < g_score.get(nxt, 10**9):
                    came_from[nxt] = current
                    g_score[nxt] = tentative_g
                    h_val = self.manhattan(nxt, goal)
                    f_val = tentative_g + h_val
                    counter += 1
                    heapq.heappush(open_heap, (f_val, h_val, counter, nxt))

        return []

    def _plan_path(self, start: Coord, target: Coord, count_as_replan: bool) -> None:
        """Gọi A* lập đường đi mới và lưu lại làm kế hoạch hiện tại."""
        if count_as_replan:
            self.replan_count += 1
        self.current_target = target
        self.current_path = self.astar(start, target)
        self.path_index = 0

    @staticmethod
    def _reconstruct_path(came_from: Dict[Coord, Coord], current: Coord) -> List[Coord]:
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def _fallback_action(self, pos: Coord) -> str:
        """Chọn một hành động hợp lệ không đâm tường nếu không có kế hoạch."""
        r, c = pos
        for action in ACTIONS:
            dr, dc = DELTAS[action]
            if self.is_walkable(r + dr, c + dc):
                return action
        return "UP"

    def _find_cell(self, symbol: str) -> Coord:
        for r, row in enumerate(self.grid):
            for c, ch in enumerate(row):
                if ch == symbol:
                    return (r, c)
        raise ValueError(f"Không tìm thấy ký hiệu '{symbol}' trên bản đồ.")


class MDPAgent:
    """Finite-horizon value iteration with a delivery bonus during planning only."""

    def __init__(self):
        self.indices = {}
        self.policy = []

    def reset(self, obs):
        """Initialize the agent for a new episode (obs: dict)."""
        # Read the current map and build its MDP.
        # Do not assume a fixed map, starting position, or random seed.
        grid = obs['grid']
        pickup = tuple(obs['pickup'])
        goal = tuple(obs['goal'])
        slip = obs['slip_probability']
        rewards = obs['rewards']
        deltas = tuple(DELTAS[action] for action in ACTIONS)
        probabilities = (1.0 - slip, slip / 2.0, slip / 2.0)
        delivery_bonus = 100.0

        def manhattan(position, target):
            return abs(position[0] - target[0]) + abs(position[1] - target[1])

        cells = {
            (row, col)
            for row, line in enumerate(grid)
            for col, tile in enumerate(line)
            if tile != '#'
        }
        states = [
            (row, col, carrying)
            for row, col in sorted(cells)
            for carrying in (False, True)
        ]
        self.indices = {state: index for index, state in enumerate(states)}
        terminal = (*goal, True)
        dynamics = []

        for state in states:
            if state == terminal:
                dynamics.append(())
                continue

            row, col, carrying = state
            target = goal if carrying else pickup
            before = manhattan((row, col), target)
            directed = []

            # Calculate the outcome for each actual movement direction.
            for dr, dc in deltas:
                next_position = row + dr, col + dc
                collision = next_position not in cells
                if collision:
                    next_position = row, col

                next_carrying = carrying or next_position == pickup
                picked_up = next_carrying and not carrying
                delivered = next_carrying and next_position == goal

                reward = rewards['step']
                if collision:
                    reward += rewards['collision']
                if picked_up:
                    reward += rewards['pickup']
                else:
                    reward += rewards['shaping_weight'] * (
                        before - manhattan(next_position, target)
                    )
                if delivered:
                    reward += rewards['delivery']

                successor = self.indices[(*next_position, next_carrying)]
                directed.append((successor, reward, delivered))

            # Each command can go as intended or slip to either side.
            action_models = []
            for action in range(len(ACTIONS)):
                outcomes = [
                    (p, *directed[(action + offset) % len(ACTIONS)])
                    for offset, p in zip((0, -1, 1), probabilities)
                    if p > 0.0
                ]
                immediate = sum(
                    p * (reward + delivery_bonus * delivered)
                    for p, _, reward, delivered in outcomes
                )
                successors = [
                    (p, successor)
                    for p, successor, _, delivered in outcomes
                    if not delivered
                ]
                action_models.append((immediate, successors))
            dynamics.append(action_models)

        # Finite-horizon Value Iteration. With zero steps left, future reward is zero.
        previous = [0.0] * len(states)
        self.policy = [bytes(len(states))]

        for _ in range(obs['steps_remaining']):
            values = [0.0] * len(states)
            decisions = bytearray(len(states))

            for index, actions in enumerate(dynamics):
                best = float('-inf')
                for action, (immediate, successors) in enumerate(actions):
                    value = immediate + sum(
                        p * previous[next_state]
                        for p, next_state in successors
                    )
                    if value > best:
                        best = value
                        values[index] = value
                        decisions[index] = action

            self.policy.append(bytes(decisions))
            previous = values

    def act(self, obs):
        """Choose the next action based on the CURRENT observation.

        Return exactly one of: UP, RIGHT, DOWN, LEFT.
        The environment will apply the slip probability automatically.
        """
        row, col = obs['position']
        state = (row, col, obs['carrying'])
        index = self.indices[state]
        remaining = obs['steps_remaining']
        return ACTIONS[self.policy[remaining][index]]


class QLearningAgent:
    """Tabular Q-learning, trained on a private simulator for each observation map.

    No search algorithm, Bellman planning, evaluation seeds or engine imports.
    State is (row, column, carrying); the learned policy is stationary.
    """

    TRAINING_EPISODES = 6000
    LEARNING_RATE = 0.3
    DISCOUNT = 0.999
    EPSILON_START = 1.0
    EPSILON_END = 0.05
    TRAINING_SEED = 42
    DELIVERY_BONUS = 100.0  # Chỉ dùng khi học, ưu tiên hoàn thành đường dài.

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
        dr, dc = DELTAS[direction]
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
        # Exploring Starts chỉ áp dụng cho mô phỏng huấn luyện. Loại trạng
        # thái đã giao hàng và trạng thái đứng ở P mà chưa nhận hàng.
        starts = [
            state for state in self.q
            if state[:2] != (self.goal if state[2] else self.pickup)
        ]
        for episode in range(self.TRAINING_EPISODES):
            # Xen kẽ xuất phát thật với các vị trí ở cả hai giai đoạn.
            state = self.start_state if episode % 2 == 0 else self.rng.choice(starts)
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
                if delivered:
                    reward += self.DELIVERY_BONUS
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


_MODELS = {
    "ASTAR": AStarAgent,
    "MDP": MDPAgent,
    "QLEARNING": QLearningAgent,
}


class Agent:
    """Entry point used by the official runner."""

    def reset(self, obs):
        if ALGORITHM not in _MODELS:
            raise ValueError(f"Unknown ALGORITHM {ALGORITHM!r}. Choose from {tuple(_MODELS)}")
        self.model = _MODELS[ALGORITHM]()
        self.model.reset(obs)

    def act(self, obs):
        return self.model.act(obs)
