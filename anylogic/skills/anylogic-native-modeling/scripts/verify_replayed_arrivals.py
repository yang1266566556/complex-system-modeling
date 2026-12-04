"""Require one native inject call per scheduled 100 ms tick and movement."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path


def csv_rows(path, fields):
    with path.open(newline='', encoding='utf8') as src:
        reader = csv.DictReader(src)
        if reader.fieldnames != fields:
            raise ValueError(f'{path.name}: unexpected columns')
        return list(reader)


def verify_dispatch(folder, movements, horizon_tick, ticks_per_second=10):
    if ticks_per_second != 10 or horizon_tick <= 1:
        raise ValueError('Expected a positive horizon and 100 ms ticks')
    fields = ['tick_100ms', 'movement']
    expected = csv_rows(folder/'c5_planned.csv', fields)
    dispatched = csv_rows(folder/'c5_injected.csv', fields + ['time_s'])
    if len(expected) != len(dispatched):
        raise ValueError('Planned arrivals and inject calls have different counts')
    previous = None
    for plan, log in zip(expected, dispatched):
        tick, movement = int(plan[fields[0]]), plan['movement']
        pair = (tick, movement)
        if (tick < 1 or tick >= horizon_tick or (movements is not None and movement not in movements) or not movement
                or (previous is not None and pair < previous)):
            raise ValueError('Invalid or unsorted planned arrival')
        previous = pair
        if (any(plan[k] != log[k] for k in fields) or
                not math.isclose(float(log['time_s']), tick / ticks_per_second, rel_tol=0, abs_tol=1e-6)):
            raise ValueError(f'Inject trace did not replay row {pair}')
    return Counter(r['movement'] for r in expected)



if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path)
    p.add_argument('--horizon-ticks', type=int, required=True)
    p.add_argument('--movement', action='append')
    a = p.parse_args()
    print(json.dumps(dict(verify_dispatch(a.directory, a.movement, a.horizon_ticks)), indent=2))
