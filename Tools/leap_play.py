"""Generate BP_LeapCat's event graph. All simulation coordinates are lane-local."""
import re
from leap_layout import (LANES,DEPTH,HALF_WIDTH,WALL_DEPTH,COURT_DEPTH,GRAVITY,FIRST,SECOND,WALL_UP,WALL_OUT,
                         SPEED,CHARGE,SLOW,BEES,CONTACT,WARNING,WALLS,WALL_MPC)
from chapter_playtest import _commands

FIELDS={
    'double':'''Room Wanted Center Along Height SideSpeed RiseSpeed Look MoveAxis ViewYaw ViewRate
        ForwardPos ForwardSpeed BeforeX LookX ForwardAxis AimForward CameraDepth CameraAlong
        WallX LastWallX BeeXA BeeXB
        BlockedA BlockedB BlockedC BlockedD WindowA WindowB WindowC WindowD
        BeforeY BeforeZ GroundZ SettleLeft Coyote JumpBuffer JumpKind AimSide AimYaw KickLeft HoldSeconds Power Impulse LaunchZ CruiseSpeed
        WallSide WallTime WallGrace LastWall HurtTime Flash ClockTime SimStep
        WallCount Doubles Stings Ledgers Cue TimedGlow CameraLift
        BeeYA BeeZA BeeYB BeeZB AlarmA AlarmB AttackA AttackB''',
    'bool':'CheckFeet OnFloor Spent PressedHop Finished HopHeld HitNow'
}
def sel(yes,no,cond):return f'(`KismetMathLibrary.SelectFloat` {yes} {no} {cond})'
def pick(nums):return sel(float(nums[0]),sel(float(nums[1]),float(nums[2]),'(< @Room 2.5)'),'(< @Room 1.5)')
def sound(name,vol=.48,pitch=1.):
    return f'(`GameplayStatics.PlaySound2D` "/Game/Leap/Hop{name}.Hop{name}" {vol} {pitch})'
def log(msg):return f'(`KismetSystemLibrary.PrintString` "LEAP {msg}" false true)'
def vector(slot,*args):
    return '(`KismetMaterialLibrary.SetVectorParameterValue` "/Game/Leap/MPC_Leap.MPC_Leap" "'+slot+'" (`KismetMathLibrary.MakeColor` '+' '.join(args)+'))'
def axis(a,b,c,d):
    def down(k):return f'(`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "{k}"))'
    def held(x,y):return sel('1.0','0.0',down(x) if x==y else f'(or {down(x)} {down(y)})')
    return f'(- {held(a,b)} {held(c,d)})'

def controls():
    keys={'One':'1.0','Two':'2.0','Three':'3.0','R':'@Room'}
    s=''.join(f'(event `Key|{k}` (:`Pressed` (set $Wanted {v})))\n' for k,v in keys.items())
    s+='''(event `Key|Enter`
  (:`Pressed` (if @Finished (set $Wanted (`KismetMathLibrary.SelectFloat` 1.0 (+ @Room 1.0) (> @Room 2.5))))))
(event `Key|SpaceBar`
  (:`Pressed` (if (and (== @HopHeld false) (and (== @Finished false) (<= @HurtTime 0.0))) (set $PressedHop true))))
'''
    return s

def reset():
    keep={'CheckFeet','Wanted','Room','Ledgers','HopHeld','Stings','Doubles','WallCount'}
    clears='\n    '.join(f'(set ${n} {v})' for typ,v in [('double','0.0'),('bool','false')]
                     for n in FIELDS[typ].split() if n not in keep)
    return f'''
  (if (> @Wanted 0.0)
    (set $Room @Wanted)
    (set $Wanted 0.0)
    {clears}
    (set $Center {pick([a[0] for a in LANES])})
    (set $Along {pick([a[1] for a in LANES])})
    (set $OnFloor true)
    (set $CameraAlong @Along)
    (set $Look 1.0)
    (set $Coyote 0.09)
    (set $IdleSeconds 0.0)
    (set $CameraLift {pick([165,204,148])})
    {log('READY')})
'''

def jump():
    # A tap in the final 0.10 s before contact should be a kick, never
    # consume the second jump. Do not buffer a held Space across a landing.
    gap=LANES[1][2][1][0]-HALF_WIDTH
    outer=LANES[1][2][1][1]+HALF_WIDTH
    reach=WALL_DEPTH+HALF_WIDTH
    return f'''
  (set $HopHeld (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "SpaceBar")))
  (bind orbitAxis {axis('E','E','Q','Q')})
  (set $ViewRate (`KismetMathLibrary.FInterpTo` @ViewRate (* 102.0 orbitAxis) frame 14.0))
  (if (== orbitAxis 0.0) (set $ViewRate 0.0))
  (set $ViewYaw (`KismetMathLibrary.NormalizeAxis` (+ @ViewYaw (* frame @ViewRate))))
  (bind camCos (`KismetMathLibrary.DegCos` @ViewYaw))
  (bind camSin (`KismetMathLibrary.DegSin` @ViewYaw))
  (bind rawY {axis('D','Right','A','Left')})
  (bind rawX {axis('W','Up','S','Down')})
  (bind norm {sel('0.707106781','1.0','(!= (* rawX rawY) 0.0)')})
  (set $MoveAxis (* norm (+ (* camSin rawX) (* camCos rawY))))
  (set $ForwardAxis (* norm (- (* camCos rawX) (* camSin rawY))))
  (bind steering (or (!= @MoveAxis 0.0) (!= @ForwardAxis 0.0)))
  (if (or @Finished (> @HurtTime 0.0))
    (set $MoveAxis 0.0)
    (set $ForwardAxis 0.0)
    (set $PressedHop false))
  (set $Coyote (`KismetMathLibrary.FMax` 0.0 (- @Coyote frame)))
  (set $JumpBuffer (`KismetMathLibrary.FMax` 0.0 (- @JumpBuffer frame)))
  (set $WallGrace (`KismetMathLibrary.FMax` 0.0 (- @WallGrace frame)))
  (set $Flash (`KismetMathLibrary.FMax` 0.0 (- @Flash frame)))
  (set $TimedGlow (`KismetMathLibrary.FMax` 0.0 (- @TimedGlow frame)))
  ; Only buffer when the extrapolated path actually crosses a tower footprint.
  (bind aheadX (`KismetMathLibrary.Abs` (+ @ForwardPos (* 0.105 @ForwardSpeed))))
  (bind aheadY (`KismetMathLibrary.Abs` (+ @Along (* 0.105 @SideSpeed))))
  (bind nearing (and (and (== @Room 2.0) (< @Height 396.0))
       (and (< aheadX {reach}.0) (and (> aheadY {gap}.0) (< aheadY {outer}.0)))))
  ; Kind 1 = floor, 2 = second jump, 3 = wall. A single release path
  ; commits the same previewed direction and charge for all three.
  (if (and @PressedHop (== @JumpKind 0.0))
    (if (or @OnFloor (> @Coyote 0.0))
      (set $JumpKind 1.0)
      (set $SideSpeed 0.0)
      (set $ForwardSpeed 0.0)
      (else
        (if (or (> @WallGrace 0.0) nearing)
          (set $JumpBuffer 0.135)
          (else
            (if (== @Spent false)
              (set $JumpKind 2.0)
              {log('SLOW')}
              {sound('Wind',.72)})))))
    (set $HoldSeconds 0.0)
    (set $AimSide @MoveAxis)
    (set $AimForward @ForwardAxis)
    (if (and (== steering false) (== @JumpKind 2.0))
      (set $AimSide @Look)
      (set $AimForward @LookX)))
  (set $PressedHop false)
  (if (and (or (> @JumpBuffer 0.0) (== @JumpKind 2.0)) (> @WallGrace 0.0))
    (set $JumpBuffer 0.0)
    (set $JumpKind 3.0)
    (set $HoldSeconds 0.0)
    (set $AimSide (- @LastWall))
    (set $AimForward (- @LastWallX))
    {log('WALL SLOW')})
  (if (> @JumpKind 0.0)
    (if (and steering @HopHeld)
      (bind inward (+ (* @MoveAxis @LastWall) (* @ForwardAxis @LastWallX)))
      (bind adjust {sel('(`KismetMathLibrary.FMax` 0.0 (+ 0.35 inward))',0.,'(== @JumpKind 3.0)')})
      (bind targetX (- @ForwardAxis (* @LastWallX adjust)))
      (bind targetY (- @MoveAxis (* @LastWall adjust)))
      (bind targetYaw (`KismetMathLibrary.DegAtan2` targetY targetX))
      (bind currentYaw (`KismetMathLibrary.DegAtan2` @AimSide @AimForward))
      (bind deltaYaw (`KismetMathLibrary.NormalizeAxis` (- targetYaw currentYaw)))
      (bind turnLimit (* frame 235.0))
      (set $AimYaw (`KismetMathLibrary.SelectFloat` targetYaw
         (+ currentYaw (`KismetMathLibrary.FClamp` deltaYaw (- turnLimit) turnLimit))
         (and (== @AimSide 0.0) (== @AimForward 0.0))))
      (set $AimForward (`KismetMathLibrary.DegCos` @AimYaw))
      (set $AimSide (`KismetMathLibrary.DegSin` @AimYaw)))
    (if (or (!= @AimForward 0.0) (!= @AimSide 0.0))
      (set $Look @AimSide) (set $LookX @AimForward))
    (if @HopHeld (set $HoldSeconds (`KismetMathLibrary.FMin` {CHARGE} (+ @HoldSeconds frame))))
    (set $Power (`KismetMathLibrary.FClamp` (/ (- @HoldSeconds 0.15) {CHARGE-0.15:.4f}) 0.0 1.0))
    (set $Impulse (+ {sel(WALL_OUT*1.,SPEED*1.,'(== @JumpKind 3.0)')} (* 145.0 @Power)))
    (set $LaunchZ (+ {sel(FIRST*1.,sel(SECOND*1.,WALL_UP*1.,'(== @JumpKind 2.0)') ,'(== @JumpKind 1.0)')} (* 72.0 @Power)))
    (if (== @HopHeld false)
      (set $OnFloor false)
      (set $Coyote 0.0)
      (set $RiseSpeed @LaunchZ)
      (set $SideSpeed (* @AimSide @Impulse))
      (set $ForwardSpeed (* @AimForward @Impulse))
      (set $CruiseSpeed @Impulse)
      (set $KickLeft 0.135)
      (set $Flash 0.24)
      (if (== @JumpKind 1.0) {sound('Paw')} {log('TAKEOFF')})
      (if (== @JumpKind 2.0)
        (set $Spent true)
        (set $Doubles (+ @Doubles 1.0))
        {sound('Paw',.56,1.42)}
        {log('DOUBLE')})
      (if (== @JumpKind 3.0)
        (set $Along (- @Along (* 2.0 @LastWall)))
        (set $ForwardPos (- @ForwardPos (* 2.0 @LastWallX)))
        (set $KickLeft 0.495)
        (set $WallGrace 0.0)
        (set $TimedGlow 0.29)
        (set $WallCount (+ @WallCount 1.0))
        {sound('Kick',.7)}
        {log('KICK')})
      (set $JumpKind 0.0)))
  (set $SimStep (* frame {sel(SLOW,1.0,'(> @JumpKind 1.0)')}))
  (set $ClockTime (+ @ClockTime @SimStep))
  (set $KickLeft (`KismetMathLibrary.FMax` 0.0 (- @KickLeft @SimStep)))
  (bind travelSpeed {sel(SPEED*1.,'@CruiseSpeed','@OnFloor')})
  (if (and (<= @KickLeft 0.0) (and (== @JumpKind 0.0) (<= @HurtTime 0.0)))
    (if steering (set $Look @MoveAxis) (set $LookX @ForwardAxis))
    (if (or @OnFloor steering)
      (set $ForwardSpeed (`KismetMathLibrary.FInterpTo` @ForwardSpeed (* travelSpeed @ForwardAxis) @SimStep {sel(32.,10.,'@OnFloor')}))
      (set $SideSpeed (`KismetMathLibrary.FInterpTo` @SideSpeed (* travelSpeed @MoveAxis) @SimStep {sel(32.,10.,'@OnFloor')}))))
'''

def collision():
    # The step is capped to 50 ms. Resolve the first crossed axis, preserving
    # tangential velocity. A foot may only land above the actual top footprint.
    shapes=''
    for i,(_,_,walls) in enumerate(LANES,1):
        for left,right,h in walls:
            pad=HALF_WIDTH if i==2 else 60
            a,b=left-pad,right+pad
            reach=WALL_DEPTH+pad
            center=(left+right)/2
            shapes+=f"""
  (if (and (== @Room {i}.0) (and (<= (`KismetMathLibrary.Abs` @ForwardPos) {reach}.0)
                                   (and (>= @Along {a}.0) (<= @Along {b}.0))))
    (if (and (and (>= @BeforeZ {h-1}.0) (<= (`KismetMathLibrary.Abs` @ForwardPos) {WALL_DEPTH+9}.0))
             (and (> @Along {left-12}.0) (< @Along {right+12}.0)))
      (set $GroundZ {h}.0)
      (else
        (if (< @Height {h}.0)
          (if (or (>= (`KismetMathLibrary.Abs` @BeforeX) {reach-0.01})
                (and (and (> @BeforeY {a+0.01}) (< @BeforeY {b-0.01}))
                  (< (- {reach}.0 (`KismetMathLibrary.Abs` @ForwardPos))
                     (`KismetMathLibrary.FMin` (- @Along {a}.0) (- {b}.0 @Along)))))
            (set $WallX (`KismetMathLibrary.SelectFloat` -1.0 1.0 (> @BeforeX 0.0)))
            (set $ForwardPos (* -{reach}.0 @WallX))
            (set $ForwardSpeed 0.0)
            (else
              (set $WallSide (`KismetMathLibrary.SelectFloat` 1.0 -1.0 (< @BeforeY {center})))
              (set $Along (`KismetMathLibrary.SelectFloat` {a}.0 {b}.0 (> @WallSide 0.0)))
              (set $SideSpeed 0.0)))))))"""
    return f'''
  (set $BeforeX @ForwardPos)
  (set $ForwardPos (`KismetMathLibrary.FClamp` (+ @ForwardPos (* @ForwardSpeed @SimStep)) -{COURT_DEPTH}.0 {COURT_DEPTH}.0))
  (set $BeforeY @Along)
  (set $BeforeZ @Height)
  (set $Along (`KismetMathLibrary.FClamp` (+ @Along (* @SideSpeed @SimStep)) -517.0 517.0))
  (set $Height (+ @Height (* @SimStep (- @RiseSpeed (* {GRAVITY*.5} @SimStep)))))
  (set $RiseSpeed (- @RiseSpeed (* {GRAVITY}.0 @SimStep)))
  (set $GroundZ 0.0)
  (set $WallSide 0.0)
  (set $WallX 0.0)
  {shapes}
  (set $SettleLeft (`KismetMathLibrary.FMax` 0.0 (- @SettleLeft @SimStep)))
  (if (and (<= @Height @GroundZ) (<= @RiseSpeed 0.0))
    (if (== @OnFloor false)
      (set $SettleLeft 0.24)
      {sound('Paw',.30,.78)}
      {log('LAND')})
    (set $OnFloor true)
    (set $WallSide 0.0)
    (set $WallX 0.0)
    (set $WallGrace 0.0)
    (set $JumpBuffer 0.0)
    (set $Height @GroundZ)
    (set $RiseSpeed 0.0)
    (if (> @JumpKind 1.0) (set $JumpKind 0.0))
    (set $KickLeft 0.0)
    (set $Spent false)
    (set $Coyote 0.09)
    (if (and (> @GroundZ 1.0) (and (<= @HurtTime 0.0) (== @Finished false)))
      (set $Finished true)
      (set $ForwardSpeed 0.0)
      (set $SideSpeed 0.0)
      (set $Ledgers (+ @Ledgers 1.0))
      {sound('Flag',.48)}
      {log('FLAG')})
    (else
    (set $OnFloor false)))
  (if (and (== @Room 2.0) (and (or (!= @WallSide 0.0) (!= @WallX 0.0)) (and (== @OnFloor false) (<= @HurtTime 0.0))))
    (if (<= @WallTime 0.0)
      {log('TOUCH')}
      {sound('Paw',.33)}
      (set $RiseSpeed (`KismetMathLibrary.FMin` 0.0 @RiseSpeed)))
    (set $LastWall @WallSide)
    (set $LastWallX @WallX)
    (set $WallTime (+ @WallTime @SimStep))
    (set $KickLeft 0.0)
    (set $WallGrace 0.105)
    (set $Coyote 0.0)
    (set $RiseSpeed (`KismetMathLibrary.FMax` @RiseSpeed {sel(-24.,-205.,'(< @WallTime 0.32)')}))
    (else (set $WallTime 0.0)))
'''


def bees():
    s='''
  (set $HitNow false)
  (if (> @HurtTime 0.0)
    (set $HurtTime (- @HurtTime frame))
    (if (<= @HurtTime 0.0) (set $Wanted @Room)))
'''
    for i,(base,span,h,amp,freq,phase) in zip("AB",BEES):
        s+=f'''
  (bind phase{i} (+ {phase:.3f} (* {freq} @ClockTime)))
  (bind orbitY{i} (+ {base}.0 (* {span}.0 (`KismetMathLibrary.Sin` phase{i}))))
  (bind orbitZ{i} (+ {h}.0 (* {amp}.0 (`KismetMathLibrary.Cos` (* 1.48 phase{i})))))
  (if (<= @Attack{i} 0.0)
    (set $BeeX{i} 0.0)
    (set $BeeY{i} orbitY{i})
    (set $BeeZ{i} orbitZ{i})
    (else
      (set $BeeX{i} (`KismetMathLibrary.FInterpTo` @BeeX{i} {sel('@ForwardPos',0.,'(> @Attack'+i+' 0.32)')} @SimStep 8.0))
      (set $Attack{i} (`KismetMathLibrary.FMax` 0.0 (- @Attack{i} @SimStep)))
      (set $BeeY{i} (`KismetMathLibrary.FInterpTo` @BeeY{i} {sel('@Along','orbitY'+i,'(> @Attack'+i+' 0.32)')} @SimStep 8.0))
      (set $BeeZ{i} (`KismetMathLibrary.FInterpTo` @BeeZ{i} {sel('(+ @Height 34.0)','orbitZ'+i,'(> @Attack'+i+' 0.32)')} @SimStep 8.0))))
  (bind dx{i} (- @BeeX{i} @ForwardPos))
  (bind dy{i} (- @BeeY{i} @Along))
  (bind dz{i} (- @BeeZ{i} (+ @Height 36.0)))
  (bind gap{i} (+ (* dx{i} dx{i}) (* dy{i} dy{i}) (* dz{i} dz{i})))
  (if (and (== @Room 3.0) (and (== @Finished false) (<= @HurtTime 0.0)))
    (if (and (== @OnFloor false) (and (< gap{i} {WARNING**2}.0) (<= @Attack{i} 0.0)))
      (if (<= @Alarm{i} 0.0) {sound('Alert',.29)} {log('WARN '+i)})
      (set $Alarm{i} (+ @Alarm{i} @SimStep))
      (if (>= @Alarm{i} 0.21)
        (set $Attack{i} 0.615)
        (set $Alarm{i} 0.0)
        {log('DIVE '+i)} )
      (else (set $Alarm{i} (`KismetMathLibrary.FMax` 0.0 (- @Alarm{i} (* 2.0 @SimStep))))))
    (if (< gap{i} {CONTACT**2}.0)
      (if (> @Attack{i} 0.0) {log('DIVE HIT')} (else {log('CONTACT')}))
      (set $HitNow true)))
  (`SceneComponent.K2_SetWorldLocation` @Bumble{i} (`KismetMathLibrary.MakeVector` (+ {DEPTH}.0 @BeeX{i}) (+ {LANES[2][0]}.0 @BeeY{i}) @BeeZ{i}) false false)
  (`SceneComponent.K2_SetRelativeRotation` @Bumble{i} (`KismetMathLibrary.MakeRotator` 0.0 0.0
       {sel("0.0","180.0",f"(> (`KismetMathLibrary.Cos` phase{i}) 0.0)")}) false false)
  (`SceneComponent.K2_SetRelativeRotation` @Buzz{i} (`KismetMathLibrary.MakeRotator` 0.0
    (* 31.0 (`KismetMathLibrary.Sin` (* 54.0 @ClockTime))) 0.0) false false)
  {vector('Honey'+i,'(+ '+str(float(DEPTH))+' @BeeX'+i+')','(+ '+str(float(LANES[2][0]))+' @BeeY'+i+')','@BeeZ'+i,
    sel('2.0','(* @Alarm'+i+' 4.76)','(> @Attack'+i+' 0.0)'))}
'''
    return s+f'''
  (if @HitNow
    (set $Stings (+ @Stings 1.0))
    (set $HurtTime 1.26)
    (set $JumpKind 0.0)
    (set $ForwardSpeed 0.0)
    (set $JumpBuffer 0.0)
    (set $SideSpeed -192.0)
    (set $RiseSpeed 208.0)
    (set $OnFloor false)
    {sound('Sting',.7)}
    {log('STUNG')})
'''

def occlusion():
    # Trace to the animated body, not the tail, paws, or the character origin.
    # Rise2 is a single collision-free mesh, so clip each finite sightline
    # against the individual masonry boxes from the gameplay layout.
    bones=('pelvis','thigh_l','thigh_r','spine_01','spine_02','spine_03',
           'clavicle_l','clavicle_r','neck_01','head')
    s='''
  (bind eye (`SceneComponent.K2_GetComponentLocation` cam))
  (bind epsilon (`KismetMathLibrary.MakeVector` 0.001 0.001 0.001))
'''
    for j,bone in enumerate(bones):
        s+=f'''
  (bind joint{j} (`SceneComponent.GetSocketLocation` @Tabby "{bone}"))
  (bind dir{j} (`KismetMathLibrary.Subtract_VectorVector` joint{j} eye))
  (bind ray{j} (`KismetMathLibrary.Multiply_VectorVector`
     (`KismetMathLibrary.Vector_GetSignVector` dir{j})
     (`KismetMathLibrary.Vector_ComponentMax` epsilon (`KismetMathLibrary.Vector_GetAbs` dir{j}))))
'''
    for label,(room,left,right,top) in zip('ABCD',WALLS):
        s+=f'''
  (set $Blocked{label} 0.0)
  (if (and (== @Room {room}.0) (< @Height {top}.0))
    (bind low{label} (`KismetMathLibrary.Subtract_VectorVector`
        (`KismetMathLibrary.MakeVector` {DEPTH-WALL_DEPTH}.0 {left}.0 0.0) eye))
    (bind high{label} (`KismetMathLibrary.Subtract_VectorVector`
        (`KismetMathLibrary.MakeVector` {DEPTH+WALL_DEPTH}.0 {right}.0 {top}.0) eye))
'''
        hits=[]
        for j in range(len(bones)):
            k=label+str(j)
            s+=f'''
    (bind a{k} (`KismetMathLibrary.Divide_VectorVector` low{label} ray{j}))
    (bind b{k} (`KismetMathLibrary.Divide_VectorVector` high{label} ray{j}))
    (bind enter{k} (`KismetMathLibrary.GetMaxElement` (`KismetMathLibrary.Vector_ComponentMin` a{k} b{k})))
    (bind leave{k} (`KismetMathLibrary.GetMinElement` (`KismetMathLibrary.Vector_ComponentMax` a{k} b{k})))
'''
            hits.append(sel(1.,0.,f'(< (`KismetMathLibrary.FMax` 0.0 enter{k}) (`KismetMathLibrary.FMin` 1.0 leave{k}))'))
        # Six covered points open the window. Five hold it, four close it.
        # Fully clear sightlines and standing on the cap always restore immediately.
        s+=f"""
    (set $Blocked{label} (+ {' '.join(hits)})))
  (if (< @Blocked{label} 5.0)
    (set $Window{label} 0.0)
    (else
      (if (or (>= @Blocked{label} 6.0) (> @Window{label} 0.0))
        (set $Window{label} (`KismetMathLibrary.FMin` 1.0 (+ @Window{label} (* 9.0 frame)))))))
"""
    return s+f'''
  (`KismetMaterialLibrary.SetVectorParameterValue` "{WALL_MPC}.MPC_LeapStone" "Body"
    (`KismetMathLibrary.MakeColor` (.x joint4) (.y joint4) (.z joint4) 1.0))
  (`KismetMaterialLibrary.SetVectorParameterValue` "{WALL_MPC}.MPC_LeapStone" "Openings"
    (`KismetMathLibrary.MakeColor` @WindowA @WindowB @WindowC @WindowD))
'''

def show():
    # Reuse the original animation blueprint and fur leaders. Sequence time
    # follows vertical speed so slowing the leap also slows the pose.
    s=f'''
  (if (and @OnFloor (> @HurtTime 0.0)) (set $SideSpeed 0.0) (set $ForwardSpeed 0.0))
  (bind catX (+ {DEPTH}.0 @ForwardPos))
  (bind catY (+ @Center @Along))
  (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` catX catY @Height) false false)
  (bind hitShake (* (`KismetMathLibrary.FMax` 0.0 (- @HurtTime 0.94)) 38.0 (`KismetMathLibrary.Sin` (* @HurtTime 73.0))))
  (bind cam @MeadowCamera)
  ; Keep the ground pivot independent of the jump. Orbit on real time.
  (set $CameraDepth (`KismetMathLibrary.FInterpTo` @CameraDepth @ForwardPos frame 10.0))
  (set $CameraAlong (`KismetMathLibrary.FInterpTo` @CameraAlong @Along frame 10.0))
  (bind pivotX (+ {DEPTH}.0 (* 0.88 @CameraDepth)))
  (bind pivotY (+ @Center (* 0.77 @CameraAlong)))
  (`SceneComponent.K2_SetWorldLocation` cam (`KismetMathLibrary.MakeVector`
     (- pivotX (* 1523.62 camCos)) (+ pivotY hitShake (* -1523.62 camSin)) (+ 1066.85 @CameraLift)) false false)
  (`SceneComponent.K2_SetRelativeRotation` cam (`KismetMathLibrary.MakeRotator` 0.0 -35.0 @ViewYaw) false false)
  (bind running (and @OnFloor (> (+ (* @SideSpeed @SideSpeed) (* @ForwardSpeed @ForwardSpeed)) 144.0)))
  (if (or running (== @OnFloor false))
    (set $IdleSeconds 0.0)
    (else (set $IdleSeconds (+ @IdleSeconds @SimStep))))
  (bind grip (and (> @WallGrace 0.0) (== @OnFloor false)))
  (bind face (`KismetMathLibrary.SelectFloat` @LastWall @Look grip))
  (bind faceX (`KismetMathLibrary.SelectFloat` @LastWallX @LookX grip))
  (bind anim (cast `/Game/Trail/Tabby/ABP_Tabby` (`SkeletalMeshComponent.GetAnimInstance` @Tabby)))
  (bind airborne (and (== @OnFloor false) (<= @HurtTime 0.0)))
  (bind blend (`KismetMathLibrary.FClamp` (- 0.5 (* 0.00061 @RiseSpeed)) 0.0 1.0))
  (bind flight (`KismetMathLibrary.SelectFloat` 1.0 0.0 airborne))
  ; Collision and animation use the same support plane. Compute the time
  ; remaining until paws touch it, even when landing high on a short arc.
  (bind clearance (`KismetMathLibrary.FMax` 0.0 (- @Height @GroundZ)))
  (bind fallSpeed (`KismetMathLibrary.FMax` 0.0 (- @RiseSpeed)))
  (bind contactTime (/ (- (`KismetMathLibrary.Sqrt` (+ (* fallSpeed fallSpeed) (* {2*GRAVITY}.0 clearance))) fallSpeed) {GRAVITY}.0))
  ; Jump_End plants its toes at 0.233s. Hold that clip across contact and
  ; play through its crouch while blending out, never flash back to Jump_Start.
  ; The mesh evaluates the new pose one simulation step after the pawn
  ; moves. Lead contact by that step to plant the back paws at low FPS.
  (bind plant (`KismetMathLibrary.FClamp` (`KismetMathLibrary.FMax` (* 0.00031 fallSpeed) (- (+ 0.233 @SimStep) contactTime)) 0.0 0.233))
  (bind grounded (and @OnFloor (== @JumpKind 0.0)))
  (bind landClock (`KismetMathLibrary.SelectFloat` (- 0.473 @SettleLeft) plant grounded))
  (bind comingDown (`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.FClamp` (* 9.0 (- blend 0.50)) 0.0 1.0) grounded))
  (bind settle (`KismetMathLibrary.FClamp` (* @SettleLeft 5.5) 0.0 1.0))
  (bind tip (`KismetMathLibrary.FClamp` (/ clearance 72.0) 0.0 1.0))
  (bind tilt (`KismetMathLibrary.SelectFloat` -43.0 (* -0.017 @RiseSpeed flight tip) grip))
  (`SceneComponent.K2_SetRelativeRotation` @Heading (`KismetMathLibrary.MakeRotator` 0.0 tilt (`KismetMathLibrary.DegAtan2` (- face) (- faceX))) false false)
  ; Cancel only the lift still baked into the current pose. Jump_End
  ; unwinds ~59 cm of toe travel over its first 0.21s (smoothstep).
  (bind phase (`KismetMathLibrary.FClamp` (/ plant 0.21) 0.0 1.0))
  (bind liftEnd (* 59.0 (- 1.0 (* phase phase (- 3.0 (* 2.0 phase))))))
  (bind liftStart (* 67.0 (`KismetMathLibrary.FClamp` (* 3.1 blend) 0.0 1.0)))
  (bind poseLift (* flight (+ (* (- 1.0 comingDown) liftStart) (* comingDown liftEnd))))
  (bind meshDrop (`KismetMathLibrary.FMin` poseLift clearance))
'''
    def weight(test):return sel(1.,0.,test)
    for name,value,interp in [
        ('Rest',weight('(and (> @IdleSeconds 3.8) (<= @HurtTime 0.0))'),7),
        ('Stride',weight('running'),22),('Walking',weight('running'),22),('Pace','1.31',0),
        ('Launch',sel('(* 0.118 @Power)','(+ 0.12 (* 0.378 blend))','(== @JumpKind 1.0)'),0),('Landing','landClock',0),
        ('Descent','comingDown',0),
        ('Flight',sel('0.62',sel('settle','flight','grounded'),'(== @JumpKind 1.0)'),30),('Dazed',weight('(> @HurtTime 0.0)'),18)]:
        prop='`/Game/Trail/Tabby/ABP_Tabby.'+name+'`'
        if interp:value=f'(`KismetMathLibrary.FInterpTo` ({prop} anim) {value} @SimStep {interp}.0)'
        s+=f'  (set {prop} anim {value})\n'
    return s+f'''
  ; The grass cap extends half a centimetre above its collision plane.
  ; The skeleton's idle/plant crossfade lowers the pads by ~1.2 cm at
  ; half weight. Use the actual blend so the correction ends with it.
  (bind capSkin (`KismetMathLibrary.SelectFloat` 0.5 0.0 (> @GroundZ 0.0)))
  (bind poseWeight (`/Game/Trail/Tabby/ABP_Tabby.Flight` anim))
  (bind blendLift (`KismetMathLibrary.SelectFloat` (* 4.8 poseWeight (- 1.0 poseWeight)) 0.0 grounded))
  (`SceneComponent.K2_SetRelativeLocation` @Heading (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.SelectFloat` (* 53.0 faceX) 0.0 grip) (`KismetMathLibrary.SelectFloat` (* 53.0 face) 0.0 grip) (+ capSkin blendLift (- meshDrop))) false false)
  (set $Cue 0.0)
  (if (and airborne (== @Spent false)) (set $Cue 1.0))
  (if @Spent (set $Cue 2.0))
  (if (> @JumpKind 1.0) (set $Cue 3.0))
  (if (> @TimedGlow 0.0) (set $Cue 4.0))
  (if (and grip (== @JumpKind 0.0)) (set $Cue 5.0))
  (if (== @JumpKind 1.0) (set $Cue 10.0))
  (if (and (== @Room 3.0) (> (+ @AlarmA @AlarmB @AttackA @AttackB) 0.0)) (set $Cue 6.0))
  (if (> @HurtTime 0.0) (set $Cue 7.0))
  (if @Finished (set $Cue {sel('9.0','8.0','(== @Room 3.0)')}))
  {vector('Lesson','@Room','@Cue','@JumpKind','@HurtTime')}
  {occlusion()}
  (`KismetMaterialLibrary.SetVectorParameterValue` "/Game/Meadow/Materials/MPC_Valley.MPC_Valley" "LeftBoot"
     (`KismetMathLibrary.MakeColor` catX catY (`KismetMathLibrary.SelectFloat` 1.0 0.0 @OnFloor) 0.0))
  {vector('Paws','catX','catY','@Height','@Power')}
  {vector('Arc','(* @AimForward @Impulse)','(* @AimSide @Impulse)','@LaunchZ','(`KismetMathLibrary.FMax` @Flash @TimedGlow)')}
'''

def inspect_feet():
    # Previous frame's evaluated skeleton, before moving the actor again.
    def point(name):
        return f'(.z (`SceneComponent.GetSocketLocation` @Tabby "{name}"))'
    def pair(name):
        return f'(`KismetMathLibrary.FMin` {point(name+"_l")} {point(name+"_r")})'
    def emit(value):
        return f'(`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` {value}) false true)'
    return f"""
  (if (and @CheckFeet (and (> @GroundZ 0.0) (<= @RiseSpeed 0.0)))
    {log('PAWS')}
    {emit('@GroundZ')}
    {emit('(- @Height @GroundZ)')}
    {emit("(- "+pair('fingers_02')+" @GroundZ)")}
    {emit("(- "+pair('ball_02')+" @GroundZ)")}
    {emit("(- "+point('spine_02')+" @GroundZ)")})
"""

def tests():
    # Built-in UE key injection. Release direction keys explicitly between trials.
    # All three jumps are press / steer / release. Hold the air and wall
    # shots past the old automatic timeout to ensure neither fires early.
    trial=[.65,'Shot','+D','+SpaceBar',.095,'-SpaceBar',.335,'+SpaceBar',.57,
           '#JumpKind','#Doubles','Shot','-SpaceBar',.26,'Shot',.65,'-D','#Ledgers','Shot',
           'Enter',.31,'+D','+SpaceBar',.09,'-SpaceBar',.39,'-D','Shot',
           '+SpaceBar',.62,'#JumpKind','#WallCount','Shot','-SpaceBar',.29,'Shot',.30,
           '+SpaceBar',.16,'Shot','-SpaceBar',.94,'Shot','#WallCount','#Ledgers',
           'Enter',.23,'+D','+SpaceBar',.09,'-SpaceBar',.54,'Shot',.27,'-D','Shot',
           1.55,'#Stings','R',.18,'+D','+SpaceBar',.085,'-SpaceBar',.35,
           '+SpaceBar',.365,'Shot','-SpaceBar',.35,'Shot',.88,'-D','Shot','#Ledgers','#Stings',.23,'Quit']
    edge=[.55,'+SpaceBar',1.32,'#Height','#Power','#JumpKind','Shot','-SpaceBar',.37,'#Height',
          .78,'#Height','#Doubles','+D','+SpaceBar',.10,'-SpaceBar',.29,'-D','+SpaceBar',
          .08,'+A',.86,'-A','#AimSide','#JumpKind','Shot','-SpaceBar',.105,'#SideSpeed','#RiseSpeed',
          'SpaceBar',1.33,'#Height','#Doubles','Two',.2,'+A','+SpaceBar',.092,'-SpaceBar',.24,'#Along',
          '+SpaceBar',.12,'-SpaceBar','-A',.65,'#WallCount','Shot',2.25,'#Height',
          'Three',.34,'+D',.53,'-D',.12,'SpaceBar',.43,'Shot',1.97,'#Stings','Quit']
    free=[.65,'+W',.50,'-W',.16,'#ForwardPos','Shot','+D',1.10,'-D',.19,'#Along','#Height','Shot',
          '+S',.37,'-S',.22,'#ForwardPos','Shot','R',.22,'+W','+D',.36,'#ForwardSpeed','#SideSpeed','Shot',
          '-D','-W',.25,'R',.26,'+E',.74,'#ViewYaw','-E',.22,'#ViewYaw','Shot',
          '#Along','+W',.29,'-W',.16,'#Along','+Q',.42,'-Q',.22,'#ViewYaw','Shot',
          'R',.3,'+W','+SpaceBar',.08,'-SpaceBar',.25,'-W','+SpaceBar','+D',.43,'-D',
          '#AimForward','#AimSide','Shot','-SpaceBar',1.22,'#Height','#ForwardPos','Shot',
          'Three',.25,'+S',.53,'-S',.2,'+D','+SpaceBar',.12,'-SpaceBar',.53,'Shot',.46,'-D',
          '#Stings','#ForwardPos','Shot',.29,
          'Two',.28,'+S',.523,'-S',.16,'+D',.647,'-D',.19,'#ForwardPos','#Along','Shot',
          '+W','+SpaceBar',.12,'-SpaceBar',.33,'-W',.074,'#LastWallX','Shot',
          '+SpaceBar',.54,'#JumpKind','Shot','-SpaceBar',.12,'#ForwardSpeed','#WallCount','Shot',1.4,'Quit']
    orbit=[.57,'+E',.86,'Shot',.91,'Shot',.85,'Shot',.915,'-E',.25,'Shot',
           'Two',.45,'+Q',.92,'-Q',.23,'Shot','+W','+SpaceBar',.19,'-SpaceBar',.43,'-W','Shot',
           '+SpaceBar',.58,'Shot','-SpaceBar',.58,'Shot',.85,'Shot',
           'Three',.43,'+E',.51,'-E',.32,'Shot','+W','+D',.36,'-D','-W',.25,'Shot',.43,'Quit']
    # Walk up to the front face, around its left edge and across the back.
    # Test partial coverage, a camera reversal, a landing and both shared towers.
    def probe(*labels):
        return [v for label in labels for v in ('#Blocked'+label,'#Window'+label)]+['Shot']
    cover=[.63,'+S',.49,'-S',.2,'+D',1.09,'-D',.13,'+W',.53,'-W',.24,'#ForwardPos',
           *probe('A'),'R',.31,'+W',.5,'-W',.21,'+D',.76,'-D',.14,'#Along',*probe('A'),
           '+D',.056,'-D',.15,'#Along',*probe('A'),'+D',.26,'-D',.16,'#Along',*probe('A'),
           '+S',.32,'-S',.22,'#ForwardPos',*probe('A'),'+E',1.80,'-E',.23,*probe('A'),
           'R',.24,'+D','+SpaceBar',.095,'-SpaceBar',.335,'+SpaceBar',.57,'-SpaceBar',.91,
           '-D','#Height',*probe('A'),'Two',.37,*probe('B','C'),'+E',.94,'-E',.2,*probe('B','C'),
           '+Q',1.84,'-Q',.23,*probe('B','C'),'Three',.33,*probe('D'),.18,'Quit']
    # Reproduce the high landing from the right wall onto the left tower.
    landing=[.39,'Two',.23,'+SpaceBar',.74,'-SpaceBar',.46,'+D','+SpaceBar',.40,
             '-SpaceBar',.435,'-D',.12,'+SpaceBar',.39,'-SpaceBar',.55,'Shot',
             .045,'Shot',.045,'Shot',.045,'Shot',.045,'Shot',.045,'Shot',.06,'Shot',.32,
             '#Height','#Ledgers','Shot',.18,'Quit']
    return f'''  (bind opts (`KismetSystemLibrary.GetCommandLine`))
  (set $CheckFeet (or (`KismetSystemLibrary.ParseParam` opts "LeapLand") (`KismetSystemLibrary.ParseParam` opts "LeapPaws")))
  (if (`KismetSystemLibrary.ParseParam` opts "LeapLand")
    {_commands(landing)})
  (if (`KismetSystemLibrary.ParseParam` opts "LeapCover")
    {_commands(cover)})
  (if (`KismetSystemLibrary.ParseParam` opts "LeapOrbit")
    {_commands(orbit)})
  (if (`KismetSystemLibrary.ParseParam` opts "LeapFree")
    {_commands(free)})
  (if (`KismetSystemLibrary.ParseParam` opts "LeapEdge")
    {_commands(edge)})
  (if (`KismetSystemLibrary.ParseParam` opts "LeapTest")
    {_commands(trial)})'''

def graph(layers):
    links=''.join(f'  (`SkinnedMeshComponent.SetLeaderPoseComponent` @Tuft{i:02} @Tabby true false)\n' for i in range(1,layers+1))
    source=controls()+f'''(event `self.ReceiveBeginPlay`
  (set $Wanted 1.0)
{links}{tests()})
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind pc (`GameplayStatics.GetPlayerController` 0))
  (bind frame (`KismetMathLibrary.FMin` 0.05 DeltaSeconds))
  {inspect_feet()}{reset()}{jump()}{collision()}{bees()}{show()})
'''
    source=re.sub(r'@(\w+)',r'(`self.\1`)',source)
    source=re.sub(r'\$(\w+)',r'`self.\1`',source)
    depth=0
    for line in source.splitlines():
        depth+=line.count('(')-line.count(')')
        assert depth>=0,line
    assert depth==0,depth
    return source
