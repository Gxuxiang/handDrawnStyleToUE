"""Compile independently ticking flower visitors and the associated scenery.
Each visitor has a separate transform, wings, home, phase, vigilance and escape.
"""
from chapters import OUTINGS,BED,key,pick
import flight

def rig(u,component,named,root):
    def part(name,mesh,parent=None,scale=1.):
        m=component(name,u.StaticMeshComponent,root if parent is None else named[parent])
        m.set_mobility(u.ComponentMobility.MOVABLE)
        # The pawn moves after the flock tick. Only the butterfly body and
        # wings should inherit a parent transform, never the scenery.
        m.set_editor_property('absolute_location', parent is None)
        m.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        m.set_editor_property('cast_shadow',False)
        m.set_editor_property('relative_scale3d',u.Vector(scale,scale,scale))
        path='/Game/Trail/Meshes/SM_'+mesh
        asset=u.load_asset(path)
        assert asset,path
        m.set_static_mesh(asset)
    for i in range(3):
        base=component('Visitor'+str(i),u.SceneComponent,root)
        base.set_mobility(u.ComponentMobility.MOVABLE)
        base.set_editor_property('absolute_location', True)
        for kind,keyname in [('Body','Butterfly'),('Port','WingL01'),('Starboard','WingR01')]:
            part(kind+str(i),keyname,'Visitor'+str(i))
        part('Flowers'+str(i),'NectarBank')
        part('Cover'+str(i),'GlenCover')
        part('Ahead'+str(i),'InstinctDust',scale=.85+i*.25)
    part('Pollen','NectarBank',scale=1.52)
    part('Circle','CatLanding',scale=2.75)

def move(name,x,y,z):
    return f'    (`SceneComponent.K2_SetWorldLocation` (`self.{name}`) (`KismetMathLibrary.MakeVector` {x} {y} {z}) false false)\n'

def rotate(name,roll,yaw='0.0'):
    return f'    (`SceneComponent.K2_SetRelativeRotation` (`self.{name}`) (`KismetMathLibrary.MakeRotator` {roll} 9.0 {yaw}) false false)\n'

def wings(left,right,idx,species):
    out=''
    for s in sorted(set(species)):
        out+=f'    (if (== {idx} {s}.0)\n'
        for comp,side in [(left,'L'),(right,'R')]:
            n=f'SM_Wing{side}{s+1:02}'
            out+=f'      (`StaticMeshComponent.SetStaticMesh` (`self.{comp}`) "/Game/Trail/Meshes/{n}.{n}")\n'
        out+='    )\n'
    return out

def reset():
    # Plant each patch once per outing. Hidden slots stay below the meadow.
    out='    (bind plantBeds (or (== (`self.Stage`) 1.0) (== (`self.Stage`) 2.0)))\n'
    for i in range(3):
        rows=[vis[i] if i<len(vis) else (-1,0,0,0) for _,vis,_ in OUTINGS]
        for j,n in enumerate(['Breed','BaseX','BaseY','BaseZ']):
            out+=f'    (set `self.{n}{i}` {pick([r[j] for r in rows])})\n'
        for n in 'Alert Escape DriftX DriftY Driven Mood Vx Vy Vz Stalked'.split():
            out+=f'    (set `self.{n}{i}` 0.0)\n'
        out+=f'    (set `self.Cycle{i}` {i*1.45+0.16:.2f})\n'
        for x in 'XYZ':
            out+=f'    (set `self.Petal{x}{i}` (`self.Base{x}{i}`))\n'
        out+=f"""    (set `self.Alive{i}` (`KismetMathLibrary.SelectFloat` 1.0 0.0 (and (> (`self.Stage`) 0.0) (>= (`self.Breed{i}`) 0.0))))
"""
        z=f'(`KismetMathLibrary.SelectFloat` 0.0 -1900.0 (and plantBeds (>= (`self.Breed{i}`) 0.0)))'
        x,y=f'(`self.BaseX{i}`)',f'(`self.BaseY{i}`)'
        out+=move(f'Flowers{i}',x,y,z)
        out+=move(f'Cover{i}',x,f'(+ {y} {125 if i==0 else -125}.0)',z)
        out+=wings('Port'+str(i),'Starboard'+str(i),f'(`self.Breed{i}`)',[r[0] for r in rows if r[0]>=0])
    return out

def visitor_path(i, sym, clock, escape, base, drift):
    """The same species path drives the mesh and the short wind-up forecast."""
    return f"""
    (bind service{i} (`KismetMathLibrary.FClamp` (+ 0.76 (* 1.56 (`KismetMathLibrary.Sin` (* 1.11 {clock})))) 0.0 1.0))
    (bind sipping{i} (`KismetMathLibrary.SelectFloat` service{i} 0.0 (and lowMeadow (< {escape} 0.001))))
    (bind panic{i} (`KismetMathLibrary.Sin` (* 1.745329 {escape})))
    (bind reach{i} (* (- 1.0 (* 0.94 sipping{i})) (`KismetMathLibrary.SelectFloat` 0.35 1.0 herd)))
    {flight.curve(sym,clock,f'v{i}')}
    (bind nx{i} (+ {base('X')} (* reach{i} v{i}offX) (* 122.0 panic{i} {drift('X')})))
    (bind ny{i} (+ {base('Y')} (* reach{i} v{i}offY) (* 122.0 panic{i} {drift('Y')})))
    (bind nz{i} (+ {base('Z')} (* reach{i} v{i}offZ) (* 115.0 panic{i})))
"""


def forecast():
    # Estimate displacement over a leap using the next point on the actual
    # curve. Ground butterflies meet the descending paw, high ones meet it earlier.
    def field(name):
        return flight.choose([f'(`self.{name}{j}`)' for j in range(3)],'(`self.ActiveSlot`)')
    path=visitor_path('Lead', '(`self.ActiveSpecies`)', 'leadClock', 'leadEscape',
                      lambda axis:field('Base'+axis), lambda axis:field('Drift'+axis))
    return f"""
      (bind leadTime (`KismetMathLibrary.SelectFloat` 0.34 0.48 (or highTrail airHunt)))
      (bind leadClock (+ {field('Cycle')} leadTime))
      (bind leadEscape (`KismetMathLibrary.FMax` 0.0 (- (`self.Alarm`) leadTime)))
      (bind extrapolate (`KismetMathLibrary.SelectFloat` 0.0 (/ 0.52 leadTime) classic))
      {path}
      (set `self.SweepX` (- rangeX (* extrapolate (- nxLead (`self.FlyX`)))))
      (set `self.SweepY` (- rangeY (* extrapolate (- nyLead (`self.FlyY`)))))
      (set `self.SweepZ` (- (* 4.0 power) (* extrapolate (- nzLead (`self.FlyZ`)))))
"""


def tick_visitor(i):
    k=str(i)
    sym=f'(`self.Breed{i}`)'
    path=visitor_path(i,sym,f'(`self.Cycle{i}`)',f'(`self.Escape{i}`)',
                      lambda axis:f'(`self.Base{axis}{i}`)',lambda axis:f'(`self.Drift{axis}{i}`)')
    out=f"""
  (bind bx{i} (`self.BaseX{i}`))
  (bind by{i} (`self.BaseY{i}`))
  (bind home{i} (and (> (`self.Alive{i}`) 0.5) (== (`self.Driven{i}`) 0.0)))
  (if home{i}
    (set `self.Cycle{i}` (+ (`self.Cycle{i}`) dt))
    (set `self.Escape{i}` (`KismetMathLibrary.FMax` 0.0 (- (`self.Escape{i}`) dt)))
    (bind sx{i} (- (`self.PetalX{i}`) (.x pos)))
    (bind sy{i} (- (`self.PetalY{i}`) (.y pos)))
    (bind length{i} (`KismetMathLibrary.FMax` 1.0 (`KismetMathLibrary.Sqrt` (+ (* sx{i} sx{i}) (* sy{i} sy{i})))))
    (bind inactive{i} (< (`self.Escape{i}`) 0.001))
    (bind rustle{i} (and sneakHunt (and walking (< length{i} 145.0))))
    (bind startle{i} (and (and inactive{i} (== highTrail false)) (and (== concealed false) (and (< length{i} {flight.profile(3,sym)}) (or noise rustle{i})))))
    (set `self.Alert{i}` (`KismetMathLibrary.FClamp` (+ (`self.Alert{i}`) (* dt (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` 4.4 1.85 noise) -1.7 startle{i}))) 0.0 1.0))
    (bind push{i} (and herd (and inactive{i} (and (< length{i} 178.0) (and noise (> (+ (* steerX sx{i}) (* steerY sy{i})) (* length{i} 0.32)))))))
    (bind spook{i} (and (== herd false) (and (== highTrail false) (>= (`self.Alert{i}`) 0.99))))
    (if (or spook{i} push{i})
      (set `self.DriftX{i}` (/ sx{i} length{i}))
      (set `self.DriftY{i}` (/ sy{i} length{i}))
      (if spook{i}
        (set `self.Alarms` (+ (`self.Alarms`) 1.0))
        (`KismetSystemLibrary.PrintString` "GARDEN FLEE" false true))
      (if push{i}
        (bind facing{i} (+ (* (`self.DriftX{i}`) (- {BED[0]}.0 bx{i})) (* (`self.DriftY{i}`) (- {BED[1]}.0 by{i}))))
        (if (> facing{i} 112.0)
          (set `self.Driven{i}` 0.01)
          (`KismetSystemLibrary.PrintString` "GARDEN DRIVE" false true))
        (if (<= facing{i} 112.0)
          (set `self.BadDrives` (+ (`self.BadDrives`) 1.0))
          (set `self.WrongFlash` 1.7)
          (`KismetSystemLibrary.PrintString` "GARDEN WRONG SIDE" false true)))
      (set `self.Alert{i}` 0.0)
      (set `self.Stalked{i}` 0.0)
      (set `self.Escape{i}` 1.8))
    {path}
    (set `self.Mood{i}` (`KismetMathLibrary.SelectFloat` 3.0 (`KismetMathLibrary.SelectFloat` 2.0 (`KismetMathLibrary.SelectFloat` 1.0 0.0 (> sipping{i} 0.75)) (> (`self.Alert{i}`) 0.16)) (> (`self.Escape{i}`) 0.05)))
"""
    for axis in 'XYZ':
        u=axis.lower()
        out+=f"""    (set `self.V{u}{i}` (`KismetMathLibrary.FInterpTo` (`self.V{u}{i}`) (/ (- n{u}{i} (`self.Petal{axis}{i}`)) (`KismetMathLibrary.FMax` 0.001 dt)) dt 15.0))
    (set `self.Petal{axis}{i}` n{u}{i})
"""
    out+=f"""  )
  (if (and (> (`self.Driven{i}`) 0.0) (< (`self.Driven{i}`) 1.0))
    (set `self.Driven{i}` (`KismetMathLibrary.FMin` 1.0 (+ (`self.Driven{i}`) (* dt 1.20))))
    (bind pct{i} (`self.Driven{i}`))
    (set `self.PetalX{i}` (+ (* (- 1.0 pct{i}) bx{i}) (* pct{i} {(i-1)*33}.0)))
    (set `self.PetalY{i}` (+ (* (- 1.0 pct{i}) by{i}) (* pct{i} {BED[1]+(i-1)*54}.0)))
    (set `self.PetalZ{i}` (+ 85.0 (* 88.0 (`KismetMathLibrary.Sin` (* 3.141593 pct{i})))))
    (if (>= pct{i} 1.0)
      (set `self.TagCount` (+ (`self.TagCount`) 1.0))
      (set `self.Deliveries` (+ (`self.Deliveries`) 1.0))
      (set `self.HerdFlash` 1.15)
      (`KismetSystemLibrary.PrintString` "GARDEN POLLINATED" false true)))
  (bind placed{i} (> (`self.Alive{i}`) 0.5))
"""
    out+=move('Visitor'+k,f'(`self.PetalX{i}`)',f'(`self.PetalY{i}`)',f'(`KismetMathLibrary.SelectFloat` (`self.PetalZ{i}`) -1850.0 placed{i})')
    out+=f"""  (bind wing{i} (+ 10.0 (* {flight.profile(5,sym)} (`KismetMathLibrary.SelectFloat` 0.27 1.0 (or (>= (`self.Driven{i}`) 1.0) (or (== (`self.Mood{i}`) 1.0) (and (== {sym} 5.0) (< (`KismetMathLibrary.Cos` (* 2.41661 (`self.Cycle{i}`))) -0.52))))) (`KismetMathLibrary.Sin` (* (`self.Cycle{i}`) {flight.profile(4,sym)})))))
"""
    out+=rotate('Port'+k,'wing'+k)+rotate('Starboard'+k,'(- wing'+k+')')
    out+=rotate('Visitor'+k,f'(* 7.0 (`KismetMathLibrary.Sin` (* 4.0 (`self.Cycle{i}`))))',f'(`KismetMathLibrary.FClamp` (* -0.15 (`self.Vy{i}`)) -35.0 35.0)')
    out+=f"""
  (bind dx{i} (- (`self.PetalX{i}`) (.x pos)))
  (bind dy{i} (- (`self.PetalY{i}`) (.y pos)))
  (bind dist{i} (+ (* dx{i} dx{i}) (* dy{i} dy{i})))
  ; During deliberate aim favour the target along the ray, even when the
  ; other flower is nearer behind the kitten. Physical contact stays local.
  (bind projected{i} (+ (* dx{i} (`self.AimX`)) (* dy{i} (`self.AimY`))))
  (bind offRay{i} (- (* dx{i} (`self.AimY`)) (* dy{i} (`self.AimX`))))
  (bind aligned{i} (and (and (> projected{i} 36.0) (< projected{i} 530.0)) (< (`KismetMathLibrary.Abs` offRay{i}) 105.0)))
  (bind priority{i} (+ dist{i} (`KismetMathLibrary.SelectFloat` 340000.0 0.0 (and aimAtVisitor (== aligned{i} false)))))
  (if (and home{i} (< priority{i} (`self.Nearest`)))
    (set `self.Nearest` priority{i})
    (set `self.ActiveSlot` {i}.0)
    (set `self.ActiveSpecies` {sym})
    (set `self.TargetMode` (`self.Mood{i}`))
    (set `self.FlyX` (`self.PetalX{i}`))
    (set `self.FlyY` (`self.PetalY{i}`))
    (set `self.FlyZ` (`self.PetalZ{i}`))
    (set `self.Alarm` (`self.Escape{i}`)))
"""
    return out
def tick():
    out=f"""
  (bind classic (== (`self.Stage`) 0.0))
  (bind herd (== (`self.Stage`) 5.0))
  (bind highTrail (== (`self.Stage`) 4.0))
  (bind sneakHunt (== (`self.Stage`) 2.0))
  (bind airHunt (== (`self.Stage`) 3.0))
  (bind lowMeadow (or sneakHunt (== (`self.Stage`) 1.0)))
  (bind steerX (- (`KismetMathLibrary.SelectFloat` 1.0 0.0 (or {key("W")} {key("Up")})) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (or {key("S")} {key("Down")}))))
  (bind steerY (- (`KismetMathLibrary.SelectFloat` 1.0 0.0 (or {key("D")} {key("Right")})) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (or {key("A")} {key("Left")}))))
  (bind quiet (or {key("LeftControl")} {key("RightControl")}))
  (bind walking (and (and (== quiet false) (or (!= steerX 0.0) (!= steerY 0.0))) (and (and (== (`self.Winding`) false) (<= (`self.Airtime`) 0.0)) (and (<= (`self.PawLeft`) 0.0) (<= (`self.StunLeft`) 0.0)))))
  (bind noise (and walking (or {key("LeftShift")} {key("RightShift")})))
  (set `self.HideInGrass` false)
  (bind aimAtVisitor (and (== highTrail false) (and (`self.Winding`) (>= (`self.HoldTime`) 0.225))))
  (set `self.Nearest` 90000000.0)
"""
    for i in range(3):
        out+=f"""  (if (and (and lowMeadow (>= (`self.Breed{i}`) 0.0)) (and (< (`KismetMathLibrary.Abs` (- (.x pos) (`self.BaseX{i}`))) 93.0) (< (`KismetMathLibrary.Abs` (- (.y pos) (+ (`self.BaseY{i}`) {125 if i==0 else -125}.0))) 122.0)))
    (set `self.HideInGrass` true))
"""
    out+='  (bind concealed (and (`self.HideInGrass`) (and (== noise false) (< (.z pos) 36.0))))\n'
    out+=move('Pollen','0.0','2370.0','(`KismetMathLibrary.SelectFloat` 0.0 -1400.0 herd)')
    out+=move('Circle','0.0','2370.0','(`KismetMathLibrary.SelectFloat` (+ 19.0 (* 6.0 (`KismetMathLibrary.Sin` (* 5.0 t)))) -1600.0 herd)')
    out+=''.join(tick_visitor(i) for i in range(3))
    out+="""
  (bind feeding (== (`self.TargetMode`) 1.0))
  (if classic
    (set `self.ActiveSpecies` (`self.TagCount`))
"""
    # Preserve the original continuous course. Wake its original target only in classic.
    out+=flight.motion().split('  (bind scareRadius')[0]+'  )\n'
    idx='(`self.ActiveSpecies`)'
    for name,n in [('scareRadius',3),('catchRadius',1),('catchHeight',2)]:
        out+=f'  (bind {name} {flight.profile(n,idx)})\n'
    out+="""
  (bind routeId (`KismetMathLibrary.SelectFloat` (`self.TagCount`) (`KismetMathLibrary.SelectFloat` (`self.ActiveSpecies`) 0.0 highTrail) classic))
  (bind elevated (or airHunt (> routeId 0.5)))
  (bind advanced (> routeId 1.5))
"""
    return out

def sense():
    out=''
    for i in range(3):
        def coord(a):
            v=flight.choose([f'(`self.V{a.lower()}{j}`)' for j in range(3)],'(`self.ActiveSlot`)')
            return f'(+ (`self.Fly{a}`) (* {round((i+1)*.09,2)} {v}))'
        out+=move('Ahead'+str(i),coord('X'),coord('Y'),f'(`KismetMathLibrary.SelectFloat` {coord("Z")} -1800.0 (and (and (`self.Focusing`) liveTarget) (== classic false)))')
    return out

def capture():
    out="""
    (if (== classic false)
      (set `self.VisibleSpecies` (`self.ActiveSpecies`))
"""
    for i in range(3):
        out+=f"""      (if (== (`self.ActiveSlot`) {i}.0)
        (set `self.Alive{i}` 0.0)
        {move('Visitor'+str(i),'0.0','0.0','-1850.0')})
"""
    out+=wings('WingL','WingR','(`self.ActiveSpecies`)',range(6))
    return out+"""    )
    (if perfectHit
      (set `self.PerfectFlash` 1.35)
      (set `self.Perfects` (+ (`self.Perfects`) 1.0))
      (set `self.FocusReserve` 1.0)
      (`KismetSystemLibrary.PrintString` "PERFECT CATCH" false true))
"""


def scatter():
    # Scatter only the nearby visitor. A failed catch cannot displace a butterfly already headed for the pollination bed.
    out=''
    for i in range(3):
        out+=f"""
    (if (and (and (== (`self.ActiveSlot`) {i}.0) (< distance 172.0)) (and lowMeadow (and (> (`self.Alive{i}`) 0.5) (< (`self.Escape{i}`) 0.05))))
      (set `self.DriftX{i}` (/ tx denom))
      (set `self.DriftY{i}` (/ ty denom))
      (set `self.Alert{i}` 0.0)
      (set `self.Stalked{i}` 0.0)
      (set `self.Escape{i}` 1.8)
      (set `self.Alarms` (+ (`self.Alarms`) 1.0))
      (`KismetSystemLibrary.PrintString` "GARDEN STARTLED BY MISS" false true))
"""
    return out
