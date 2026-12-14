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

ACTIONS = ('UP', 'RIGHT', 'DOWN', 'LEFT')


class Agent:
    """Replace the placeholder logic with your team's chosen AI solution."""

    def __init__(self):
        # TODO: Initialize your model, policy, or search data structures.
        pass

    def reset(self, obs):
        """Initialize the agent for a new episode (obs: dict)."""
        # TODO: Inspect the map, initialize state, and optionally plan/train.
        # Do not assume a fixed map, starting position, or random seed.
        self.last_observation = obs

    def act(self, obs):
        """Choose the next action based on the CURRENT observation.

        Return exactly one of: UP, RIGHT, DOWN, LEFT.
        The environment will apply the slip probability automatically.
        """
        # TODO: Replace the placeholder with your team's algorithm.
        return 'UP'

    # Add your helper functions/classes in this file as needed.

import heapq
from typing import Any, Dict, List, Optional, Tuple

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


class Agent:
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

    @staticmethod
    def manhattan(a: Coord, b: Coord) -> int:
        """Heuristic khoảng cách Manhattan giữa hai ô trên

