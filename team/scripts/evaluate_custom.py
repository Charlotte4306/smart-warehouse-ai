"""Evaluate trusted agents on extra maps without modifying the supplied engine.

Run from the project root: python -m team.scripts.evaluate_custom --help
"""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
from time import perf_counter

from core.environment import ACTIONS, Config, Warehouse
from core.runner import load_agent

ROOT = Path(__file__).resolve().parents[2]


def read_maps(directory):
    maps = {}
    for path in sorted(Path(directory).glob('*.txt')):
        grid = path.read_text(encoding='utf-8-sig').splitlines()
        if any(set(row) - set('SPG#.') for row in grid):
            raise ValueError(f'Invalid symbols in {path}')
        Warehouse(grid=grid)  # Official rectangular/marker validation.
        maps[path.stem] = grid
    if not maps:
        raise ValueError(f'No .txt maps in {directory}')
    return maps


def run_custom(agent_cls, map_name, grid, seed=0, slip=0.2, capture=False):
    env = Warehouse(grid=grid, map_name=map_name, seed=seed,
                    config=Config(slip_probability=slip, max_steps=100))
    agent = agent_cls()
    obs = env.reset()
    started = perf_counter()
    agent.reset(obs)
    prepare_seconds = perf_counter() - started
    trajectory = []
    if capture:
        trajectory.append(dict(position=obs['position'], carrying=obs['carrying'],
                               action=None, reward=0, total_reward=0, success=False))
    act_seconds = 0.0
    while not env.done:
        started = perf_counter()
        action = agent.act(obs)
        act_seconds += perf_counter() - started
        if action not in ACTIONS:
            raise ValueError(f'Invalid agent action: {action!r}')
        obs, reward, _, info = env.step(action)
        if capture:
            trajectory.append(dict(position=obs['position'], carrying=obs['carrying'],
                                   action=action, reward=round(reward, 4),
                                   total_reward=round(env.total_reward, 4),
                                   success=info['success']))
    return dict(map=map_name, seed=seed, slip_probability=slip,
                success=info['success'], steps=env.steps,
                total_reward=round(env.total_reward, 3),
                prepare_seconds=round(prepare_seconds, 6),
                mean_act_ms=round(1000 * act_seconds / env.steps, 6),
                trajectory=trajectory)


def summarize(results):
    successful = [r['steps'] for r in results if r['success']]
    return dict(episodes=len(results),
                success_rate=round(sum(r['success'] for r in results) / len(results), 4),
                mean_reward=round(statistics.mean(r['total_reward'] for r in results), 3),
                mean_steps=round(statistics.mean(r['steps'] for r in results), 2),
                mean_steps_successful=round(statistics.mean(successful), 2) if successful else None,
                mean_prepare_seconds=round(statistics.mean(r['prepare_seconds'] for r in results), 6),
                results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--agent', default='team/agents/agent3.py')
    parser.add_argument('--map-dir', default='team/maps')
    parser.add_argument('--maps', nargs='+', help='Map file stems; default: all maps')
    parser.add_argument('--slips', nargs='+', type=float, default=[0.2])
    parser.add_argument('--seeds', type=int, default=10)
    parser.add_argument('--output', default='team/results/agent3/custom_eval.json')
    args = parser.parse_args()
    if args.seeds < 1 or any(not 0 <= p <= 1 for p in args.slips):
        parser.error('Require seeds >= 1 and slips in [0, 1]')
    maps = read_maps(args.map_dir)
    selected = list(maps) if args.maps is None else args.maps
    if any(name not in maps for name in selected):
        parser.error('Unknown map; use a filename without .txt')
    cls = load_agent(args.agent)
    report = dict(agent=str(Path(args.agent).resolve()),
                  agent_sha256=hashlib.sha256(Path(args.agent).read_bytes()).hexdigest(),
                  max_steps=100, seeds=list(range(args.seeds)),
                  maps={name: maps[name] for name in selected}, groups=[])
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    for name in selected:
        for slip in args.slips:
            results = [run_custom(cls, name, maps[name], seed, slip, capture=(seed == 0))
                       for seed in range(args.seeds)]
            group = dict(map=name, slip_probability=slip, **summarize(results))
            report['groups'].append(group)
            # Save progress after each group so completed measurements are preserved.
            output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
            print(f"{name} | slip={slip:g} | success={sum(r['success'] for r in results)}/{args.seeds}"
                  f" | reward={group['mean_reward']} | steps={group['mean_steps']}", flush=True)
    print(f'Saved: {output}', flush=True)


if __name__ == '__main__':
    main()
