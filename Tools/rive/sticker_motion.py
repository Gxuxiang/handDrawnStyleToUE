"""Generate the SM5 material's sticker transform from Rive registration tracks."""
import json
from pathlib import Path


def _knots(frames):
    """Keep interpolation error below 0.075px at the edge of the 420x350 sticker."""
    radius = (1, 1, 275, 210, 175)

    def error(i, a, b):
        t = (i-a) / (b-a)
        return sum(abs(p - x - (y-x)*t) * r
                   for x, y, p, r in zip(frames[a], frames[b], frames[i], radius))

    def reduce_keys(a, b):
        if b-a < 2:
            return [a]
        gap, i = max((error(i, a, b), i) for i in range(a+1, b))
        if gap < .075:
            return [a]
        return reduce_keys(a, i) + reduce_keys(i, b)

    return reduce_keys(0, len(frames)-1) + [len(frames)-1]


def transforms():
    """Use the caller's stickerFrame in [0,63]. Angles are clockwise radians."""
    frames = json.loads(Path(__file__).with_name('StickerMotion.json').read_text('utf8'))
    if len(frames) != 64 or any(len(pose) != 5 for pose in frames):
        raise ValueError('Expected 64 Rive samples of x, y, angle, scaleX and scaleY')
    keys = _knots(frames)
    x,y,angle,sx,sy = frames[0]
    lines = [
        f'float2 leafOffset = float2({x:.5f}, {y:.5f});',
        f'float leafAngle = {angle:.5f};',
        f'float2 leafScale = float2({sx:.5f}, {sy:.5f});',
        'float leafMix;'
    ]
    for a,b in zip(keys,keys[1:]):
        x,y,angle,sx,sy = (v-u for u,v in zip(frames[a],frames[b]))
        if not any((x,y,angle,sx,sy)):
            continue
        lines += [
            f'leafMix = saturate((stickerFrame - {a}.) / {b-a}.);',
            f'leafOffset += leafMix * float2({x:.5f}, {y:.5f});',
            f'leafAngle += leafMix * {angle:.5f};',
            f'leafScale += leafMix * float2({sx:.5f}, {sy:.5f});'
        ]
    return '\n'.join(lines)+'\n'
