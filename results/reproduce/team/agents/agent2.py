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
        deltas = ((-1, 0), (0, 1), (1, 0), (0, -1))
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

        self.last_observation = obs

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

    # Add your helper functions/classes in this file as needed.