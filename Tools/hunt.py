"""Compile the shared art footprints, gameplay hints and reproducible keyboard checks."""
from art.hunt_rocks import ROCKS, ORCHARD
import unreal as u
import chapters

# The campaign and garden pawns share the collision and gravity graph.
RECOVERY_FIELDS = 'ClearX ClearY ClearZ BackoffLeft'


def members(bp):
    B=u.BlueprintEditorLibrary
    B.compile_blueprint(bp)
    defaults=u.get_default_object(B.generated_class(bp))
    for typ,names in [('double',RECOVERY_FIELDS+' '+chapters.FLAGS+' '+chapters.DBLS+' '+chapters.slot_fields()), ('bool',chapters.BOOL),('string','NoteSlot'),('bool','BookHeld PasteHeld NextHeld BackHeld Reading Trial Tour FreshGuide Winding BlockX BlockY Mounted TestKeys'),
                      ('double','SimClock FlightTime VisibleSpecies FoundCount EntryNotice Sheet BookAlpha Direction TurnPct PastePct AimX AimY AimYaw TurnAge AimKeys HoldTime StunLeft PawLeft PawSide Alarm FrightLock CandidateX CandidateY '
                                'FlyZ BurstZ StandZ StartZ LandZ AimZ Lift StepZ SurfaceZ FallSpeed '
                                'CameraFloor ShotLeft ShakeLeft RouteX RouteY RouteHint StampTime AimEndX AimEndY')]:
        for name in names.split():
            try: defaults.get_editor_property(name)
            except Exception: assert B.add_member_variable(bp,name,B.get_basic_type_by_name(typ)),name

def either(items):
    if len(items)==1:return items[0]
    i=len(items)//2
    return f'(or {either(items[:i])} {either(items[i:])})'

def rect(x,y,cx,cy,w,d):
    return f'(and (< (`KismetMathLibrary.Abs` (- {x} {cx}.0)) {w}.0) (< (`KismetMathLibrary.Abs` (- {y} {cy}.0)) {d}.0))'

def solid(x,y):
    # Only test the padded facade during a low pounce. A grounded kitten uses
    # the actual lip in surface(), so dropping in front of a wall cannot trap it.
    zones=[rect(x,y,340,-425,70,125),rect(x,y,352,465,157,202)]
    return f'(or (and (and flying (and (< (.z pos) 184.0) (== roofBound false))) {either(zones)}) {rect(x,y,475,2460,16,170)})'

def roof(y,ridge,span,drop,base):
    # Mirror village.tiled_roof's curved tiles, including the raised ridge caps.
    d=f'(`KismetMathLibrary.Abs` (- {y} {ridge}.0))'
    u=f'(`KismetMathLibrary.FMin` 1.0 (/ {d} {span}.0))'
    lip=f'(`KismetMathLibrary.FMax` 0.0 (- 10.0 (* 0.48 {d})))'
    return f'(+ {base}.0 (* -{drop}.0 (+ {u} (* 0.116 (`KismetMathLibrary.Sin` (* 3.141593 {u}))))) {lip})'

def surface(x,y):
    """World Z, shared by the arc preview, flight, walking and falling."""
    value=f'(`KismetMathLibrary.FMax` 0.0 (- 38.0 (* 0.000649 {y} {y})))'
    def layer(test,z):
        nonlocal value
        if isinstance(z,int):z=str(z)+'.0'
        value=f'(`KismetMathLibrary.SelectFloat` {z} {value} {test})'
    for a,b,r in ROCKS:
        dx,dy=f'(- {x} {a+3}.0)',f'(- {y} {b-10}.0)'
        dist=f'(+ (* {dx} {dx}) (* {dy} {dy}))'
        layer(f'(< {dist} {round(r*.83)**2}.0)',f'(- {round(23+.94*r)}.0 (* {13/(r*.83)**2:.7f} {dist}))')
    for ax,left,right,h in ORCHARD:
        layer(rect(x,y,ax,(left+right)//2,27,(right-left)//2+6),h)
    layer(rect(x,y,-174,582,29,139),51)
    layer(rect(x,y,-174,-582,29,139),54)
    layer(rect(x,y,151,675,31,34),131)
    layer(rect(x,y,207,252,18,53),196)
    layer(rect(x,y,345,-425,44,128),roof(y,-425,125,64,278))
    layer(rect(x,y,360,465,133,214),roof(y,465,214,166,370))
    layer(rect(x,y,345,608,30,29),413)
    return value

def route():
    # Later tests override the next landmark when the kitten is already on it.
    # (condition, destination XY, height of marker, prompt index)
    rules=[
      ('(and third climb)', -302,-1520,88,11),
      ('(and fourth climb)',192,-2375,116,12),
      ('(and fifth climb)',305,-856,84,11),
      ('(and (and fifth climb) onBellStone)',345,-535,220,17),
      ('(and (and fifth climb) onBellRoof)',345,-425,288,20),
      ('(and sixth climb)',-174,665,51,12),
      ('(and (and sixth climb) byPost)',151,675,131,18),
      ('(and (and sixth climb) onBox)',266,655,219,19),
      ('(and (and sixth climb) onPostRoof)',266,465,380,20)]
    out="""
  (bind third (and (> (`self.TagCount`) 1.5) (< (`self.TagCount`) 2.5)))
  (bind fourth (and (> (`self.TagCount`) 2.5) (< (`self.TagCount`) 3.5)))
  (bind fifth (and (> (`self.TagCount`) 3.5) (< (`self.TagCount`) 4.5)))
  (bind sixth (> (`self.TagCount`) 4.5))
  (bind footing (`self.StandZ`))
  (bind onBellStone (and (> footing 63.0) (and (> (.x pos) 235.0) (< (`KismetMathLibrary.Abs` (+ (.y pos) 856.0)) 72.0))))
  (bind onBellRoof (and (> footing 198.0) (< (.y pos) 0.0)))
  (bind onPostRoof (and (> footing 198.0) (> (.y pos) 0.0)))
  (bind byPost (and (> footing 42.0) (and (> (.y pos) 410.0) (< (.y pos) 1200.0))))
  (bind onBox (and byPost (and (> footing 124.0) (< footing 145.0))))
  (bind needZ (`KismetMathLibrary.SelectFloat` 342.0 (`KismetMathLibrary.SelectFloat` 265.0 (`KismetMathLibrary.SelectFloat` 105.0 (`KismetMathLibrary.SelectFloat` 67.0 0.0 third) fourth) fifth) sixth))
  (bind climb (or (< footing needZ) (and advanced (> distance 450.0))))
  (set `self.RouteX` (`self.FlyX`))
  (set `self.RouteY` (`self.FlyY`))
  (set `self.StepZ` 0.0)
  (set `self.RouteHint` 13.0)
"""
    for check,x,y,h,i in rules:
        out+=f"""  (if {check}
    (set `self.RouteX` {x}.0)
    (set `self.RouteY` {y}.0)
    (set `self.StepZ` {h}.0)
    (set `self.RouteHint` {i}.0))
"""
    # A rooftop objective belongs to a butterfly, even when caught in reverse order.
    return out.replace('(`self.TagCount`)','routeId')

def solve():
    return f"""
  (set `self.CandidateX` (`KismetMathLibrary.FClamp` (+ (.x pos) mx) -464.0 470.0))
  (set `self.CandidateY` (`KismetMathLibrary.FClamp` (+ (.y pos) my) -3290.0 3290.0))
  (bind cx (`self.CandidateX`))
  (bind cy (`self.CandidateY`))
  (bind riverX (and (< (`KismetMathLibrary.Abs` (.y pos)) 230.0) (> (`KismetMathLibrary.Abs` cx) 68.0)))
  (bind roofBound (and flying (or (> (`self.LandZ`) 187.0) (> (`self.StartZ`) 187.0))))
  (set `self.BlockX` {solid('cx','(.y pos)')})
  (bind nx (`KismetMathLibrary.SelectFloat` (.x pos) cx (or riverX (`self.BlockX`))))
  (bind riverY (and (< (`KismetMathLibrary.Abs` cy) 230.0) (> (`KismetMathLibrary.Abs` nx) 68.0)))
  (set `self.BlockY` {solid('nx','cy')})
  (bind ny (`KismetMathLibrary.SelectFloat` (.y pos) cy (or riverY (`self.BlockY`))))
  (set `self.SurfaceZ` {surface('nx','ny')})
  (bind floorZ (`self.SurfaceZ`))
  (bind u (`KismetMathLibrary.FClamp` (- 1.0 (/ (- (`self.Airtime`) dt) 0.52)) 0.0 1.0))
  (bind zArc (+ (`self.StartZ`) (* 4.0 (`self.Lift`) u (- 1.0 u)) (* (- (`self.LandZ`) (`self.StartZ`)) u u)))
  ; Allow running uphill over a steep course of curved tiles, never up a wall.
  (bind wall (> floorZ (+ (`KismetMathLibrary.SelectFloat` 39.0 14.0 (> footing 195.0)) (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.FMax` zArc (`self.LandZ`)) footing flying))))
  (bind hitWall (or wall (or (`self.BlockX`) (`self.BlockY`))))
  (if (and flying hitWall)
    ; The previous arc sample may be ABOVE the obstacle's footprint. Rewind
    ; horizontally to the last clear support, keeping the actual Z and gravity.
    (set `self.Airtime` -0.22)
    (set `self.BackoffLeft` 0.12)
    (set `self.AirClaw` 0.0)
    (set `self.Linked` false)
    (set `self.Mounted` false)
    (if (== (`self.ScoredLeap`) false)
      (set `self.StunLeft` 1.35)
      (set `self.ShakeLeft` 0.30)
      (`KismetSystemLibrary.PrintString` "HUNT STUN" false true)))
  (if flying
    ; Never bookmark the top of an obstacle we are trying to clear. Store
    ; resolved coordinates before moving because position binds are live.
    (if (and (<= floorZ (+ (`self.LandZ`) 14.0)) (<= floorZ zArc))
      (set `self.ClearX` nx)
      (set `self.ClearY` ny)
      (set `self.ClearZ` floorZ))
    (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` nx ny zArc) false false)
    (if (<= (`self.Airtime`) dt)
      (set `self.StandZ` floorZ)
      (set `self.Mounted` (> floorZ 40.0))
      (if (`self.Mounted`)
        (`KismetSystemLibrary.PrintString` "TRAIL PERCH" false true)
        (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` floorZ) false true))))
  (if (== flying false)
    ; Reject blocked horizontal motion only. Fall even when the candidate
    ; step is too high, using the floor of the position we actually occupy.
    (if wall
      (set `self.CandidateX` (.x pos))
      (set `self.CandidateY` (.y pos))
      (set `self.SurfaceZ` footing))
    (bind backing (> (`self.BackoffLeft`) 0.0))
    (if backing (set `self.SurfaceZ` (`self.ClearZ`)))
    (set `self.StandZ` floorZ)
    (set `self.FallSpeed` (+ (`self.FallSpeed`) (* dt 3400.0)))
    (bind part (/ dt (`KismetMathLibrary.FMax` 0.000001 (`KismetMathLibrary.FMax` dt (`self.BackoffLeft`)))))
    (bind backX (+ (.x pos) (* part (- (`self.ClearX`) (.x pos)))))
    (bind backY (+ (.y pos) (* part (- (`self.ClearY`) (.y pos)))))
    (bind followRoof (and (== backing false) (and (> floorZ 194.0) (< (- (.z pos) floorZ) 40.0))))
    (bind descend (`KismetMathLibrary.SelectFloat` floorZ (`KismetMathLibrary.FMax` floorZ (- (.z pos) (* dt (`self.FallSpeed`)))) followRoof))
    (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.SelectFloat` backX nx backing) (`KismetMathLibrary.SelectFloat` backY ny backing) descend) false false)
    (set `self.BackoffLeft` (`KismetMathLibrary.FMax` 0.0 (- (`self.BackoffLeft`) dt)))
    (if (and (== backing false) (<= (.z pos) (+ floorZ 0.1)))
      (set `self.FallSpeed` 0.0)))
  (set `self.CameraFloor` (`KismetMathLibrary.FInterpTo` (`self.CameraFloor`) (* 0.56 (`self.StandZ`)) dt 8.0))
"""

def hints():
    v='0.0'
    for cond,i in [('(< distance 355.0)',8),('(and elevated (< distance 460.0))',16),
                   ('(and advanced (== climb false))',13),('climb','(`self.RouteHint`)'),('narrow',4),('near',1),('(> (`self.Alarm`) 0.34)',7),
                   ('(> (`self.LastMiss`) 0.0)',3),('flying',9),('swiping',10),
                   ('(== hasTarget false)',9),('charging',5),('(and charging (> (`self.AimZ`) 40.0))',15),('(and charging tooHigh)',14),('(and charging forbidden)',21),('(and charging canTap)',1),('(> (`self.SparkTime`) 0.35)',2),('stunned',6)]:
        code=str(i)+'.0' if isinstance(i,int) else i
        v=f'(`KismetMathLibrary.SelectFloat` {code} {v} {cond})'
    return v

def keyboard(leap=False,roof=False):
    # An empty tap, overshoot the rock below spawn, a stun lock check,
    # then the bell tower, a sprint and a reset. Delays are in game seconds.
    commands=[1.0,'+SpaceBar',.09,'-SpaceBar',.83,'+R',.05,'-R',.15,
              '+SpaceBar','+S',.62,'Shot',.21,'-SpaceBar','-S',.42,'Shot',
              '+SpaceBar',.13,'-SpaceBar',1.12,'+R',.05,'-R',.18,
              '+W',.04,'+SpaceBar',.62,'-SpaceBar','-W',.56,'Shot',1.48,
              '+R',.05,'-R',.15,'+LeftShift','+A',.36,'Shot',.07,'-A','-LeftShift',
              .48,'+R',.05,'-R',.35,'Quit']
    if leap:
        commands=[.65,'+SpaceBar','+A',.46,'Shot',.16,'-SpaceBar','-A',.28,'Shot',.35,'Shot',.65,'Quit']
    if roof:
        # Cross the bridge, land on the rail, the mailbox and the tiles, then walk uphill.
        commands=[.9,'+D','+LeftShift',2.55,'-D','-LeftShift',.22,'Shot',
                  '+S',.04,'+SpaceBar',.24,'-SpaceBar','-S',1.08,'Shot',
                  '+W',.04,'+SpaceBar',.77,'-SpaceBar','-W',1.08,'Shot',
                  '+SpaceBar','+W',.07,'-SpaceBar','-W',.82,'Shot',
                  '+A',1.22,'-A',.42,'Shot',.28,'+S',1.71,'-S',.23,'Shot',.28,'Quit']
    out=[]
    for cmd in commands:
        if isinstance(cmd,float):out.append(f'(`KismetSystemLibrary.Delay` {cmd})')
        else:
            if cmd[0] in '+-':
                cmd='Input.'+cmd[0]+'key '+cmd[1:]+(' 1' if cmd[0]=='+' else '')
            out.append(f'(`KismetSystemLibrary.ExecuteConsoleCommand` "{cmd}")')
    return '\n    '.join(out)
