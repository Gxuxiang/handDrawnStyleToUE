"""Practice courtyards in cm. Forward = UE X, right = UE Y, feet = UE Z."""
# World centre, local spawn, wall footprints (left, right, top).
LANES = (
    (-2370, -310, ((55, 355, 252),)),
    (-940, 0, ((-418, -176, 398), (176, 418, 398))),
    (2110, -353, ((248, 490, 132),)),
)
DEPTH = -40
HALF_WIDTH = 38
WALL_DEPTH = 86  # half extent of the stone and grass cap
COURT_DEPTH = 323
GRAVITY = 1860
FIRST = 760
SECOND = 828
WALL_UP = 832
WALL_OUT = 564
SPEED = 455
CHARGE = 1.12
SLOW = .16
# Drone path: centre, horizontal swing, height, vertical swing, angular speed, phase.
BEES = ((-104, 84, 153, 46, 1.85, 0), (119, 65, 179, 61, 2.14, 1.85))
WARNING = 119
CONTACT = 60

# Each solid gets a separate channel, even when both walls share one mesh.
WALLS = tuple((room, center + left, center + right, top)
              for room, (center, _, shapes) in enumerate(LANES, 1)
              for left, right, top in shapes)
assert len(WALLS) == 4
WALL_MPC = '/Game/Leap/MPC_LeapStone'
