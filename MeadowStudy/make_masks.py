"""Rebuild the two linear, periodic UE masks. Requires NumPy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


OUT = Path(__file__).resolve().parent


def periodic_cubic(grid, size):
    """Catmull-Rom interpolation, with samples at texel centers on a torus."""
    for axis in (0, 1):
        x = (np.arange(size) + 0.5) * grid.shape[axis] / size
        i = np.floor(x).astype(int)
        f = (x - i).reshape((-1, 1) if axis == 0 else (1, -1))
        a, b, c, d = [grid.take(i + offset, axis, mode="wrap")
                      for offset in (-1, 0, 1, 2)]
        grid = b + 0.5 * f * (c - a + f * (2*a - 5*b + 4*c - d
                                        + f * (3*(b - c) + d - a)))
    return grid


def field_noise(size=512, seed=172):
    rng = np.random.default_rng(seed)
    field = sum(0.47**k * periodic_cubic(rng.normal(size=(n, n)), size)
                for k, n in enumerate((4, 8, 16, 32, 64)))
    field = 0.5 + 0.193 * (field - field.mean()) / field.std()
    return Image.fromarray(np.rint(255 * np.clip(field, 0, 1)).astype(np.uint8))


# Each outline runs from a narrow base to a point and back.
# Coordinates are lateral displacement in widths and height in lengths.
SHAPES = [
    [(0, 0), (-.24, .21), (-.36, .53), (-.29, .72), (-.11, 1),
     (.13, .64), (.22, .44), (.18, .25)],
    [(0, 0), (-.42, .26), (-.53, .49), (-.45, .68), (-.21, .88),
     (.09, 1), (.37, .76), (.45, .54), (.33, .27)],
    [(0, 0), (-.43, .39), (-.41, .61), (-.17, .75), (.26, 1),
     (.23, .68), (.35, .44), (.28, .24)],
    [(0, 0), (-.32, .19), (-.46, .63), (.04, 1), (.48, .54), (.29, .25)],
]


def leaf_strokes(size=1024, count=16, oversample=4, seed=241):
    rng = np.random.default_rng(seed)
    s = size * oversample
    out = Image.new("L", (s, s), 128)
    draw = ImageDraw.Draw(out)
    # Jittered cell positions avoid both rows and wide empty areas.
    roots = (np.indices((count, count)).reshape(2, -1).T
             + rng.uniform(-.04, 1.04, (count*count, 2))) * (s / count)
    rng.shuffle(roots)
    for x, y in roots:
        n = rng.integers(3, 6)
        # The tile covers 200 cm in world space.
        scale = rng.uniform(5.6, 9.8) * s / 200
        tilt = rng.uniform(-.52, .52)
        spread = rng.uniform(.66, 1.12)
        angles = tilt + np.linspace(-spread, spread, n) + rng.uniform(-.1, .1, n)
        polarity = rng.choice([-1, 1])
        for j in rng.permutation(n):
            angle = angles[j]
            dx, dy = np.sin(angle), -np.cos(angle)
            length = scale * rng.uniform(.82, 1.15) * (1 - .16 * abs(angle - tilt))
            width = length * rng.uniform(.37, .58)
            bend = rng.uniform(-.24, .24)
            shape = SHAPES[rng.integers(len(SHAPES))]
            points = []
            for u, v in shape:
                along = v * length
                across = (u + bend * v**2) * width
                points.append((round(x + along*dx - across*dy),
                               round(y + along*dy + across*dx)))
            sign = polarity if rng.random() < .74 else -polarity
            value = int(128 + sign * rng.integers(40, 125))
            # Draw copies at the opposite edges, including diagonal corners.
            xs, ys = zip(*points)
            for ox in (-s, 0, s):
                if max(xs) + ox < 0 or min(xs) + ox >= s:
                    continue
                for oy in (-s, 0, s):
                    if max(ys) + oy >= 0 and min(ys) + oy < s:
                        draw.polygon([(px+ox, py+oy) for px, py in points], fill=value)
    # Use a box average so no filter taps outside the periodic domain are needed.
    return out.resize((size, size), Image.Resampling.BOX)


if __name__ == "__main__":
    for name, make in (("T_FieldNoise", field_noise), ("T_LeafStrokes", leaf_strokes)):
        mask = make()
        mask.convert("RGB").save(OUT / (name + ".png"))
        a = np.asarray(mask, dtype=float) / 255
        print(f"{name} {mask.size} mean={a.mean():.4f} std={a.std():.4f}")
