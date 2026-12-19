"""Run the three agents on identical maps, seeds and slip settings."""
import argparse
import csv
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal, ROUND_HALF_UP
from statistics import mean

from core.environment import Config, MAPS, Warehouse
from core.runner import evaluate, load_agent
from .evaluate_custom import ROOT, read_maps, run_custom, summarize

TEAM = ROOT / 'team'
RESULTS = TEAM / 'results'
SLIPS = (0.0, 0.2, 0.4)
SEEDS = range(10)
NAMES = {'agent1': 'A*', 'agent2': 'MDP', 'agent3': 'Q-learning'}


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def custom_episode(job):
    path, name, grid, slip, seed = job
    return run_custom(load_agent(path), name, grid, seed, slip, capture=(seed == 0))


def run(name, pool, maps):
    path = TEAM / 'agents' / (name + '.py')
    out = RESULTS / name
    out.mkdir(parents=True, exist_ok=True)
    cls = load_agent(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    # Each task creates a fresh agent, even when the board and slip repeat.
    jobs = ((path, board, grid, p, s) for board, grid in maps.items()
            for p in SLIPS for s in SEEDS)
    rows = pool.map(custom_episode, jobs)
    for p in SLIPS:
        result = evaluate(cls, seeds=SEEDS, slip_probability=p)
        save(out / f'eval_slip{round(p*10):02d}.json', result)
        print(name, 'official', p, result['mean_reward'], flush=True)
    groups = []
    for board in maps:
        for p in SLIPS:
            batch = [next(rows) for _ in SEEDS]
            groups.append(dict(map=board, slip_probability=p, **summarize(batch)))
        print(name, board, 'complete', flush=True)
    report = dict(agent=path.relative_to(ROOT).as_posix(), agent_sha256=digest,
                  max_steps=100, seeds=list(SEEDS), maps=maps, groups=groups)
    save(out / 'custom_slip_comparison.json', report)
    if name == 'agent3':
        measurements = []
        for p in SLIPS:
            for board in MAPS:
                agent = cls()
                agent.reset(Warehouse(board, config=Config(slip_probability=p)).reset())
                measurements.append(dict(map=board, slip=p, **agent.training_stats))
        save(out / 'training_metadata.json', dict(
            algorithm='Q-learning with exploring starts', python=platform.python_version(),
            agent_sha256=digest, parameters={k: v for k, v in vars(cls).items() if k.isupper()},
            training_measurements=measurements,
            note='Separate training runs include alternate starts. Timings depend on machine load.'))


def metrics(rows):
    successful = [r['steps'] for r in rows if r['success']]
    reward = mean(Decimal(str(r['total_reward'])) for r in rows)
    return [len(rows), len(successful), len(successful) / len(rows),
            reward.quantize(Decimal('0.001'), rounding=ROUND_HALF_UP),
            round(mean(r['steps'] for r in rows), 2),
            round(mean(successful), 2) if successful else '']


def write_tables():
    fields = ['episodes', 'successes', 'success_rate', 'mean_reward',
              'mean_steps', 'mean_steps_successful']
    summary, comparison = [], []
    for name, label in NAMES.items():
        folder = RESULTS / name
        groups = json.loads((folder / 'custom_slip_comparison.json').read_text())['groups']
        for p in SLIPS:
            official = json.loads((folder / f'eval_slip{round(p*10):02d}.json').read_text())
            custom = [r for g in groups if g['slip_probability'] == p for r in g['results']]
            summary.append(['official', label, p, *metrics(official['results'])])
            summary.append(['custom', label, p, *metrics(custom)])
    variants = {}
    for variant, folder in [('original', 'agent3_original'), ('improved', 'agent3')]:
        data = json.loads((RESULTS / folder / 'custom_slip_comparison.json').read_text())
        variants[variant] = {(g['map'], g['slip_probability']): g['results'] for g in data['groups']}
    for p in SLIPS:
        for board in ['all', *data['maps']]:
            for variant, groups in variants.items():
                rows = [r for (m, s), batch in groups.items()
                        if s == p and board in ('all', m) for r in batch]
                comparison.append([board, p, variant, *metrics(rows)])
    for file, header, rows in [
        ('summary.csv', ['dataset', 'agent', 'slip'], summary),
        ('agent3/comparison.csv', ['map', 'slip', 'variant'], comparison)
    ]:
        with (RESULTS / file).open('w', encoding='utf8', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(header + fields)
            writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--tables-only', action='store_true')
    args = parser.parse_args()
    if not args.tables_only:
        maps = read_maps(TEAM / 'maps')
        with ProcessPoolExecutor(args.workers) as pool:
            for name in NAMES:
                run(name, pool, maps)
    write_tables()
