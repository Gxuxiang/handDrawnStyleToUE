"""Compile the shared art footprints, gameplay hints and reproducible keyboard checks."""
from art.hunt_rocks import ROCKS, COURSES, STUMPS
import unreal as u

def members(bp):
    B=u.BlueprintEditorLibrary
    B.compile_blueprint(bp)
    defaults=u.get_default_object(B.generated_class(bp))
    for typ,names in [('bool','Winding BlockX BlockY Mounted TestKeys'),
                      ('double','AimX AimY HoldTime StunLeft PawLeft PawSide Alarm FrightLock CandidateX CandidateY '
                                'FlyZ BurstZ StandZ StartZ LandZ AimZ Lift StepZ SurfaceZ FallSpeed '
                                'CameraFloor ShotLeft ShakeLeft RouteX RouteY')]:
        for name in names.split():
            try: defaults.get_editor_property(name)
            except Exception: assert B.add_member_variable(bp,name,B.get_basic_type_by_name(typ)),name

def either(items):
    if len(items)==1:return items[0]
    i=len(items)//2
    return f'(or {either(items[:i])} {either(items[i:])})'

def solid(x,y):
    zones=[]
    for cx,cy,r in ROCKS:
        a=f'(- {x} {cx}.0)'
        b=f'(- {y} {cy}.0)'
        zones.append(f'(< (+ (* {a} {a}) (* {b} {b})) {(r+31)**2}.0)')
    # Pad facades by the cat's shoulders. Coordinates are UE X (north), Y (east).
    for front,left,right in [(231,-585,-261),(156,235,706),(458,2290,2630)]:
        zones.append(f'(and (> {x} {front}.0) (and (> {y} {left}.0) (< {y} {right}.0)))')
    return either(zones)

def surface(x,y):
    """One set of footprints for the reticle, landing, and stepping off a rim."""
    value=f'(`KismetMathLibrary.FMax` 0.0 (- 38.0 (* 0.000649 {y} {y})))'
    for h in sorted({p[2] for p in STUMPS}):
        circles=[]
        for a,b,z,r in STUMPS:
            if h==z:
                dx,dy=f'(- {x} {a}.0)',f'(- {y} {b}.0)'
                circles.append(f'(< (+ (* {dx} {dx}) (* {dy} {dy})) {r*r}.0)')
        value=f'(`KismetMathLibrary.SelectFloat` {h}.0 {value} {either(circles)})'
    return value

def path_axis(index):
    value=['(`self.FlyX`)','(`self.FlyY`)'][index]
    for i,route in enumerate(COURSES):
        for point in reversed(route):
            check=f'(and (< (`KismetMathLibrary.Abs` (- (`self.TagCount`) {i}.0)) 0.5) (< (`self.StandZ`) {point[2]-1}.0))'
            value=f'(`KismetMathLibrary.SelectFloat` {point[index]}.0 {value} {check})'
    return value

def solve():
    return f"""
  (set `self.CandidateX` (`KismetMathLibrary.FClamp` (+ (.x pos) mx) -464.0 470.0))
  (set `self.CandidateY` (`KismetMathLibrary.FClamp` (+ (.y pos) my) -3290.0 3290.0))
  (bind cx (`self.CandidateX`))
  (bind cy (`self.CandidateY`))
  (bind riverX (and (< (`KismetMathLibrary.Abs` (.y pos)) 230.0) (> (`KismetMathLibrary.Abs` cx) 68.0)))
  (set `self.BlockX` {solid('cx','(.y pos)')})
  (bind nx (`KismetMathLibrary.SelectFloat` (.x pos) cx (or riverX (`self.BlockX`))))
  (bind riverY (and (< (`KismetMathLibrary.Abs` cy) 230.0) (> (`KismetMathLibrary.Abs` nx) 68.0)))
  (set `self.BlockY` {solid('nx','cy')})
  (bind ny (`KismetMathLibrary.SelectFloat` (.y pos) cy (or riverY (`self.BlockY`))))
  (set `self.SurfaceZ` {surface('nx','ny')})
  (bind floorZ (`self.SurfaceZ`))
  (bind u (`KismetMathLibrary.FClamp` (- 1.0 (/ (- (`self.Airtime`) dt) 0.52)) 0.0 1.0))
  (bind zArc (+ (`self.StartZ`) (* 4.0 (`self.Lift`) u (- 1.0 u)) (* (- (`self.LandZ`) (`self.StartZ`)) u u)))
  ; A targeted rim accepts the approach. Other trunks stop the cat below their tops.
  (bind wall (> floorZ (+ 8.0 (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.FMax` zArc (`self.LandZ`)) (`self.StandZ`) flying))))
  (bind hitWall (or wall (or (`self.BlockX`) (`self.BlockY`))))
  (if (and flying hitWall)
    (set `self.Airtime` -0.22)
    (if (== (`self.ScoredLeap`) false)
      (set `self.StunLeft` 1.35)
      (set `self.ShakeLeft` 0.30)
      (`KismetSystemLibrary.PrintString` "HUNT STUN" false true)))
  (if (== wall false)
    (if flying
      (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` nx ny zArc) false false)
      (if (<= (`self.Airtime`) dt)
        (set `self.StandZ` floorZ)
        (set `self.Mounted` (> floorZ 80.0))
        (if (`self.Mounted`)
          (`KismetSystemLibrary.PrintString` "TRAIL PERCH" false true)
          (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` floorZ) false true))))
    (if (== flying false)
      (set `self.StandZ` floorZ)
      (set `self.FallSpeed` (+ (`self.FallSpeed`) (* dt 3400.0)))
      (bind descend (`KismetMathLibrary.FMax` floorZ (- (.z pos) (* dt (`self.FallSpeed`)))))
      (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` nx ny descend) false false)
      (if (<= (.z pos) (+ floorZ 0.1))
        (set `self.FallSpeed` 0.0))))
  (set `self.CameraFloor` (`KismetMathLibrary.FInterpTo` (`self.CameraFloor`) (* 0.56 (`self.StandZ`)) dt 8.0))
"""

def hints():
    v='0.0'
    for cond,i in [('(< distance 355.0)',8),('(and elevated (< distance 460.0))',16),
                   ('(and advanced (== climb false))',13),('climb',11),('(and climb (> (`self.StandZ`) 80.0))',12),('narrow',4),('near',1),('(> (`self.Alarm`) 0.34)',7),
                   ('(> (`self.LastMiss`) 0.0)',3),('flying',9),('swiping',10),
                   ('charging',5),('(and charging (> (`self.AimZ`) 80.0))',15),('(and charging tooHigh)',14),('(and charging canTap)',1),('(> (`self.SparkTime`) 0.35)',2),('stunned',6)]:
        v=f'(`KismetMathLibrary.SelectFloat` {i}.0 {v} {cond})'
    return v

def keyboard(leap=False):
    # An empty tap, full jump into the rock below spawn, a stun lock check,
    # then the bell tower, a sprint and a reset. Delays are in game seconds.
    commands=[1.0,'+SpaceBar',.09,'-SpaceBar',.83,'+R',.05,'-R',.15,
              '+SpaceBar','+S',.71,'Shot',.56,'-SpaceBar','-S',.42,'Shot',
              '+SpaceBar',.13,'-SpaceBar',1.12,'+R',.05,'-R',.18,
              '+SpaceBar','+W',.86,'-SpaceBar','-W',.56,'Shot',1.48,
              '+R',.05,'-R',.15,'+LeftShift','+A',.36,'Shot',.07,'-A','-LeftShift',
              .48,'+R',.05,'-R',.35,'Quit']
    if leap:
        commands=[.65,'+SpaceBar','+A',.46,'Shot',.16,'-SpaceBar','-A',.28,'Shot',.35,'Shot',.65,'Quit']
    out=[]
    for cmd in commands:
        if isinstance(cmd,float):out.append(f'(`KismetSystemLibrary.Delay` {cmd})')
        else:
            if cmd[0] in '+-':
                cmd='Input.'+cmd[0]+'key '+cmd[1:]+(' 1' if cmd[0]=='+' else '')
            out.append(f'(`KismetSystemLibrary.ExecuteConsoleCommand` "{cmd}")')
    return '\n    '.join(out)
