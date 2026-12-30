"""Check the game events from three UE runs. No engine or third-party dependencies."""
import argparse
import re
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_log(path):
    text = path.read_text(encoding='utf-8-sig', errors='replace')
    for line in text.splitlines():
        if re.search(r'LogScript: Warning:|Error: |Failed to compile Material|NOTES SAVE FAILED', line):
            raise ValueError(f'{path}: {line[:200]}')
    return re.findall(r'LogBlueprintUserMessages: .*?\] (.+)', text)


def values(events, key):
    return [float(events[i + 1]) for i, event in enumerate(events) if event == key]


def verify(keys, tour, reload, classic=None):
    for marker in ['HUNT CANCEL', 'HUNT AIR CLAW', 'HUNT LINKED LANDING',
                   'NOTES OPEN', 'NOTES CLOSED', 'GARDEN DRIVE', 'GARDEN WRONG SIDE']:
        require(marker in keys, 'Missing action: ' + marker)
    require(values(keys,'KEYS Pick') == [5,1], 'Map wrap failed')
    require(0 < values(keys, 'KEYS FocusReserve')[0] < 1, 'Focus reserve did not drain')
    require(values(keys,'KEYS ChainBest')[0] >= 2, 'Landing not linked')
    require(values(keys,'KEYS TagCount') == [1], 'No successful flower delivery')
    require(values(keys,'KEYS BadDrives') == [1], 'Wrong direction not registered')

    require(values(tour, 'CHAPTER START') == [1,2,3,4,5], 'Five outings not started in order')
    scores = values(tour, 'CHAPTER WON')
    require(len(scores) == 5 and all(s in (1,2,3) for s in scores), f'Incomplete results: {scores}')
    require(tour.count('NOTES DISCOVERED') == 6, 'Missing or duplicate specimen')
    boundaries = [i for i, name in enumerate(tour) if name == 'CHAPTER START'] + [len(tour)]
    for i, expected in enumerate([3,2,2,2,0]):
        events = tour[boundaries[i]:boundaries[i+1]]
        require(events.count('TRAIL CAUGHT') == expected, f'Wrong capture count, stage {i+1}')
        if i == 2:
            require(events.count('HUNT AIR CLAW') >= 2 and 'PERFECT CATCH' in events,
                    'Air reach or perfect catch missing')
        if i == 3:
            require('HUNT LINKED LANDING' in events and events.count('TRAIL PERCH') >= 5,
                    'Incomplete roof route')
        if i == 4:
            require(events.count('GARDEN POLLINATED') == 3, 'Incorrect delivery count')
    require(values(reload, 'NOTES LOADED') == [6], 'Journal did not persist')
    require(values(reload, 'TOTAL STARS') == [sum(scores)], 'Best scores did not persist')
    require(values(reload, 'KEYS Sheet') == [2], 'Cannot page forward twice')
    if classic is not None:
        require(classic.count('TRAIL CAUGHT') == 6 and 'TRAIL WON' in classic,
                'Classic 6-butterfly hunt incomplete')
    print(f'OK: 5 stages, {int(sum(scores))}/15 stars, 6 species, 3 deliveries, input and reload checks.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for cmd in ('keys', 'tour', 'reload'):
        parser.add_argument(cmd, type=Path)
    parser.add_argument('--classic', type=Path)
    args = parser.parse_args()
    verify(read_log(args.keys), read_log(args.tour), read_log(args.reload),
           read_log(args.classic) if args.classic else None)
