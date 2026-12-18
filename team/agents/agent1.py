"""
Tác tử AI cho bài toán Smart Warehouse (Người 1 - A* Baseline).

Phương pháp:
- Sử dụng thuật toán tìm kiếm heuristic A* với khoảng cách Manhattan
  (chấp nhận được và nhất quán trên lưới 4 hướng có chi phí mỗi bước bằng 1)
  để tìm đường đi ngắn nhất cho từng chặng:
    + Chặng 1 (carrying = False): từ vị trí hiện tại đến điểm nhận hàng P.
    + Chặng 2 (carrying = True): từ vị trí hiện tại đến điểm giao hàng G.
- Xử lý môi trường ngẫu nhiên (trượt):
    + Lưu đường đi dự kiến và vị trí kỳ vọng ở bước tiếp theo.
    + Ở mỗi bước `act(obs)`, nếu robot bị trượt lệch khỏi ô dự kiến, va tường
      đứng tại chỗ, hoặc vừa nhận hàng xong (đổi mục tiêu sang G), tác tử sẽ
      gọi lại A* để cập nhật kế hoạch mới từ vị trí thực tế.
"""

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
