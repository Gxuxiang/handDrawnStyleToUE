"""Check the game events from UE playtests. No engine or third-party dependencies."""
import argparse
import math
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


def verify_aim(events):
    """Compare the actual controller heading, landing marker and leap at 30 fps."""
    def pairs(name):
        xs = values(events, 'KEYS ' + name + 'X')
        ys = values(events, 'KEYS ' + name + 'Y')
        require(len(xs) == len(ys), f'Missing {name} coordinate')
        return list(zip(xs, ys))

    directions = pairs('Aim')
    require(len(directions) == 6, f'Incomplete aim sequence: {directions}')
    require(all(abs(math.hypot(x, y) - 1) < 1e-5 for x, y in directions), 'Non-unit heading')
    start, turn, hold, tap, reverse, finish = directions
    require(math.dist(start, (-1, 0)) < .001, 'South heading not reached')
    require(-.97 < turn[0] < -.8 and turn[1] > 0, 'Direction snapped to an octant')
    require(turn == hold, 'Heading drifted after releasing D')
    require(.02 < math.dist(tap, hold) < .15 and tap[1] > hold[1], 'Tap not a small correction')
    require(-.8 < reverse[0] < .8 and math.dist(finish, (1, 0)) < .001, 'U-turn failed')

    require(values(events, 'HUNT LEAP') == [424], 'Premature or duplicate leap')
    marker, edge, charged_edge = pairs('AimEnd')
    leap, = pairs('Leap')
    require(math.dist(leap, (marker[0], marker[1] - 1190)) < .01, 'Jump missed the preview')
    require(math.dist(leap, (424 * tap[0], 424 * tap[1])) < .01, 'Wrong takeoff angle')
    require(abs(edge[0] + 464) < .01 and math.dist(edge, charged_edge) < .01,
            'Charging slid the marker along the edge')
    print('OK: smooth turn, hold, tap, U-turn, trajectory and boundary.')


def verify_impact(events):
    """Check interrupted arcs independently from normal perch landings."""
    def get(field):
        return values(events, 'KEYS ' + field)
    require(events.count('HUNT STUN') == 2, 'Expected rail and boulder impacts')
    require(get('FallSpeed') == [0, 0] and get('StandZ') == [0, 0], 'Incorrect contact floor')
    require(get('ChainCount') == [0, 0, 1], 'An interrupted leap built a chain')
    for index, name in enumerate(('rail', 'boulder')):
        z, middle, floor, recovered = get('PosZ')[4*index:4*index+4]
        hit, grounded, moved = get('PosX')[3*index:3*index+3]
        stunned, falling, awake = get('StunLeft')[3*index:3*index+3]
        require(stunned > falling > 0 and awake == 0, f'{name}: stun timing')
        require(z > middle >= 0 and floor == recovered == 0, f'{name}: suspended above ground')
        require(hit > grounded > moved + 20, f'{name}: missing rebound or movement after stun')
    require(get('PosZ')[-1] == 116 and values(events, 'TRAIL PERCH') == [116],
            'Direct rail landing failed')
    # Each coordinate is probed during ascent, descent and after landing.
    for component, y in [('Flowers0', -2630), ('Cover0', -2505),
                         ('Flowers1', -2050), ('Cover1', -2175)]:
        for axis, expected in zip('XYZ', (-116, y, 0)):
            samples = get(component + axis)
            require(len(samples) == 3 and all(abs(v - expected) < .01 for v in samples),
                    f'{component} moved on {axis}: {samples}')
    print('OK: both impacts recover, rail landing works and both flowerbeds stay anchored.')


def verify_capture(events):
    """Ordinary controller presses, no bot steering or forced hit states."""
    require(values(events, 'CHAPTER START') == [2, 3, 5], 'Wrong capture test levels')
    require(values(events, 'KEYS TagCount') == [1, 2, 1, 1, 2, 3], 'Unexpected capture or delivery count')
    require(values(events, 'KEYS StealthCatches') == [0, 1], 'Approach must survive releasing Ctrl')
    require(values(events, 'KEYS StarTotal') == [2, 3], 'Wrong stealth or mixed-route bonus')
    require(values(events, 'KEYS Perfects') == [0] and 'HUNT AIR CLAW' not in events,
            'Normal airborne catch should not need an extra press')
    require(values(events, 'KEYS Deliveries') == [0, 1, 1], 'A caught butterfly also pollinated')
    require(values(events, 'KEYS CatchCue') == [2, 0, 1, 1, 2, 2], 'Wrong golden ring timing')
    require(values(events, 'KEYS StateCode') == [10, 9, 11, 9, 10, 10], 'Wrong action prompt')
    require(events.count('TRAIL CAUGHT') == 6 and 'TRAIL MISS' not in events,
            'Jump or paw did not connect')
    print('OK: normal catches, golden cues, optional stealth and single scoring.')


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
        if i == 1:
            require(events.count('GARDEN STALKED CATCH') == 2 and scores[i] == 3,
                    'Two stealth approaches should award the challenge star')
        if i == 2:
            # Only one perfect extension is needed. The other catch can happen
            # on contact before the bot schedules a second press.
            require('HUNT AIR CLAW' in events and 'PERFECT CATCH' in events and scores[i] == 3,
                    'Optional air reach or perfect-catch bonus missing')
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
    parser.add_argument('--aim', type=Path)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--impact', type=Path, action='append', default=[])
    args = parser.parse_args()
    for path in args.impact:
        verify_impact(read_log(path))
    if args.capture:
        verify_capture(read_log(args.capture))
    if args.aim:
        verify_aim(read_log(args.aim))
    verify(read_log(args.keys), read_log(args.tour), read_log(args.reload),
           read_log(args.classic) if args.classic else None)
