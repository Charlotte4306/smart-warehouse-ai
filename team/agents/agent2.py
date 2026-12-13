"""Finite-horizon MDP planner. The submission uses only the observation."""

ACTIONS = ("UP", "RIGHT", "DOWN", "LEFT")
DELTAS = ((-1, 0), (0, 1), (1, 0), (0, -1))
DELIVERY_BONUS = 100.0


def state_from(obs):
    row, col = obs["position"]
    return row, col, obs["carrying"]


def manhattan(row, col, target):
    return abs(row - target[0]) + abs(col - target[1])


def build_model(obs):
    """Enumerate the outcome distribution of each action at each state."""
    grid = obs["grid"]
    pickup, goal = tuple(obs["pickup"]), tuple(obs["goal"])
    slip, rewards = obs["slip_probability"], obs["rewards"]
    cells = {
        (row, col)
        for row, line in enumerate(grid)
        for col, tile in enumerate(line)
        if tile != "#"
    }
    states = [(row, col, cargo) for row, col in sorted(cells)
              for cargo in (False, True)]
    indices = {state: index for index, state in enumerate(states)}
    terminal = indices[(*goal, True)]
    model = []

    for index, (row, col, carrying) in enumerate(states):
        if index == terminal:
            model.append(())
            continue

        target = goal if carrying else pickup
        before = manhattan(row, col, target)
        directed = []
        for dr, dc in DELTAS:
            next_position = row + dr, col + dc
            collision = next_position not in cells
            if collision:
                next_position = row, col
            next_carrying = carrying or next_position == pickup
            picked_up = next_carrying and not carrying
            delivered = next_carrying and next_position == goal
            reward = rewards["step"]
            if collision:
                reward += rewards["collision"]
            if picked_up:
                reward += rewards["pickup"]
            else:
                reward += rewards["shaping_weight"] * (
                    before - manhattan(*next_position, target)
                )
            if delivered:
                reward += rewards["delivery"]
            successor = indices[(*next_position, next_carrying)]
            directed.append((successor, reward, delivered))

        probabilities = (1.0 - slip, slip / 2.0, slip / 2.0)
        model.append(tuple(
            tuple((probability, *directed[(action + offset) % len(ACTIONS)])
                  for offset, probability in zip((0, -1, 1), probabilities)
                  if probability > 0.0)
            for action in range(len(ACTIONS))
        ))
    return indices, model


class Agent:
    """Maximize expected engine return plus a bonus for timely delivery."""

    def reset(self, obs):
        self.indices, model = build_model(obs)
        policy = [bytes(len(model))]
        previous = [0.0] * len(model)

        # Compress each action's one-step reward into a single expectation.
        # The bonus is paid once on delivery. Terminal continuation is zero.
        dynamics = [
            tuple((
                sum(p * (reward + DELIVERY_BONUS * delivered)
                    for p, _, reward, delivered in outcomes),
                tuple((p, successor) for p, successor, _, delivered in outcomes
                      if not delivered),
            ) for outcomes in actions)
            for actions in model
        ]
        for _ in range(obs["steps_remaining"]):
            values = [0.0] * len(model)
            decisions = bytearray(len(model))
            for state, actions in enumerate(dynamics):
                best = float("-inf")
                for action, (immediate, successors) in enumerate(actions):
                    value = immediate + sum(p * previous[next_state]
                                            for p, next_state in successors)
                    if value > best:
                        best = value
                        values[state] = value
                        decisions[state] = action
            policy.append(bytes(decisions))
            previous = values
        self.policy = policy

    def act(self, obs):
        remaining = obs["steps_remaining"]
        index = self.indices[state_from(obs)]
        return ACTIONS[self.policy[remaining][index]]
