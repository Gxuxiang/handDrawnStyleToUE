"""Skeletal cat integration. Used when the local coat and AnimBlueprint are present."""
from tabby_coat import OUT, PACK, LAYERS, u, lib
from unreal import BlueprintEditorLibrary as B

# Keep the framing at the cat's depth while the foreground and background
# scale with distance. Orbit the same pivot during portrait and catch zoom.
import math
DISTANCE = 1680.0
PITCH = 32.4
WIDTH = 1480.0

def camera_defaults(camera):
    pitch = math.radians(PITCH)
    camera.set_editor_properties(dict(
        relative_location=u.Vector(-DISTANCE*math.cos(pitch),0,54+DISTANCE*math.sin(pitch)),
        relative_rotation=u.Rotator(pitch=-PITCH,yaw=0,roll=0),
        projection_mode=u.CameraProjectionMode.PERSPECTIVE,
        field_of_view=math.degrees(2*math.atan(WIDTH/(2*DISTANCE))),
        use_pawn_control_rotation=False, absolute_rotation=True, auto_activate=True,
        constrain_aspect_ratio=True, aspect_ratio=16.0/9))

def installed():
    return all(lib.does_asset_exist(s) for s in (PACK+'/Meshes/Cat/SK_Cat',OUT+'/ABP_Tabby',OUT+'/M_TabbyGouache'))

def rig(bp,named,component):
    if 'Tabby' not in named:
        assert B.add_member_variable(bp,'IdleSeconds',B.get_basic_type_by_name('double'))
    sk=u.load_asset(PACK+'/Meshes/Cat/SK_Cat')
    for i in range(LAYERS+1):
        name='Tuft%02d'%i if i else 'Tabby'
        item=component(name,u.SkeletalMeshComponent,named['Tabby' if i else 'Heading'])
        item.set_mobility(u.ComponentMobility.MOVABLE)
        item.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        item.set_skeletal_mesh_asset(sk)
        item.set_editor_properties(dict(cast_shadow=not i,bounds_scale=1.24,generate_overlap_events=False))
        if i==0:
            item.set_editor_properties(dict(relative_rotation=u.Rotator(pitch=0,yaw=90,roll=0),relative_location=u.Vector(10,0,0),
                                            relative_scale3d=u.Vector(.565,.565,.565),
                                            animation_mode=u.AnimationMode.ANIMATION_BLUEPRINT,anim_class=lib.load_blueprint_class(OUT+'/ABP_Tabby')))
        item.set_material(0,u.load_asset(OUT+('/MI_Tuft_%02d'%i if i else '/M_TabbyGouache')))

def adapt(s):
    # Followers copy the one evaluated bone palette in the same component space.
    links=''.join('  (`SkinnedMeshComponent.SetLeaderPoseComponent` (`self.Tuft%02d`) (`self.Tabby`) true false)\n'%i for i in range(1,LAYERS+1))
    s=s.replace('  (bind options',links+'  (bind options')
    s=s.replace('  (if (`KismetSystemLibrary.ParseParam` options "TrailKeys")', '''  (if (`KismetSystemLibrary.ParseParam` options "StillAir")
    (`KismetMaterialLibrary.SetScalarParameterValue` "/Game/Meadow/Materials/MPC_Breeze.MPC_Breeze" "WindStrength" 0.0))
  (if (`KismetSystemLibrary.ParseParam` options "TabbyPortrait")
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key C 1")
    (`KismetSystemLibrary.Delay` 1.96)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot")
    (`KismetSystemLibrary.Delay` 1.30)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot")
    (`KismetSystemLibrary.Delay` 4.57)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot")
    (`KismetSystemLibrary.Delay` 0.36)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Quit"))
  (if (`KismetSystemLibrary.ParseParam` options "TrailKeys")''',1)
    s=s.replace('    (set `self.RunTime` 0.0)','    (set `self.RunTime` 0.0)\n    (set `self.IdleSeconds` 0.0)')
    s=s.replace('(`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0)', '(`KismetMathLibrary.MakeRotator` 0.0 0.0 34.0)')
    s=s.replace('  (bind hint ', f"""  (bind closeUp (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "C")))
  (bind camera (`self.MeadowCamera`))
  (bind blend (`KismetMathLibrary.FClamp` (`KismetMathLibrary.FMin` (* 4.2 (- 0.94 (`self.ShotLeft`))) (* 2.65 (`self.ShotLeft`))) 0.0 1.0))
  (bind focus (* blend blend (- 3.0 (* 2.0 blend))))
  (bind targetLens (`KismetMathLibrary.SelectFloat` 475.0 (- {WIDTH} (* focus {WIDTH-440.0})) closeUp))
  (bind currentLens (* 2.0 {DISTANCE} (`KismetMathLibrary.DegTan` (* 0.5 (`CameraComponent.FieldOfView` camera)))))
  (bind lensWidth (`KismetMathLibrary.FInterpTo` currentLens targetLens frame (`KismetMathLibrary.SelectFloat` 22.0 8.5 cinematic)))
  (`CameraComponent.SetFieldOfView` camera (* 2.0 (`KismetMathLibrary.DegAtan2` (* 0.5 lensWidth) {DISTANCE})))
  (bind elevation (+ 16.5 (* 18.0 focus) (* {(PITCH-16.5)/(WIDTH-475.0):.10f} (- lensWidth 475.0))))
  (bind kick (* (`self.ShakeLeft`) (`self.ShakeLeft`)))
  (bind shakeY (* 186.0 kick (`KismetMathLibrary.Sin` (* 73.0 (`self.ShakeLeft`)))))
  (bind shakeZ (* 124.0 kick (`KismetMathLibrary.Cos` (* 95.0 (`self.ShakeLeft`)))))
  (if (and (> (`self.ShakeLeft`) 0.0) (`self.TestKeys`))
    (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` shakeY) false true))
  (bind follow (`KismetMathLibrary.SelectFloat` 1.0 focus closeUp))
  (bind floorOffset (* (- 1.0 follow) (- (`self.CameraFloor`) (.z pos))))
  (`SceneComponent.K2_SetRelativeRotation` camera (`KismetMathLibrary.MakeRotator` 0.0 (- elevation) 0.0) false false)
  (bind hint """).replace('(`KismetMathLibrary.SelectFloat` (+ 2.0 amt) 1.0 aiming)', '(`KismetMathLibrary.SelectFloat` 0.0 (`KismetMathLibrary.SelectFloat` (+ 2.0 amt) 1.0 aiming) (or closeUp cinematic))')
    start=s.index('(bind step ')
    s=s[:start]+s[s.index('; Species wing swap',start):]
    start=s.index('(`SceneComponent.K2_SetRelativeLocation` (`self.Heading`)')
    s=s[:start]+s[s.index('(`SceneComponent.K2_SetWorldLocation` (`self.Flutter`)',start):]
    # Keep the simulation authoritative: use explicit sequence times for both halves.
    idx=s.rindex('  ; Weather interpolation')
    driver="""  (set `self.IdleSeconds` (`KismetMathLibrary.SelectFloat` 0.0 (+ (`self.IdleSeconds`) dt) (or (or gait charging) (or acting stunned))))
  (bind anim (cast `/Game/Trail/Tabby/ABP_Tabby` (`SkeletalMeshComponent.GetAnimInstance` (`self.Tabby`))))
  (bind remain (`self.Airtime`))
  (bind restAlpha (`KismetMathLibrary.SelectFloat` 1.0 0.0 (> (`self.IdleSeconds`) 4.0)))
  (bind groundRate (`KismetMathLibrary.SelectFloat` 0.84 1.38 slow))
  (bind crouch (`KismetMathLibrary.FClamp` (+ 0.25 (* 4.4 (`self.HoldTime`))) 0.0 1.0))
  (bind windup (`KismetMathLibrary.SelectFloat` (* 0.12 crouch) (`KismetMathLibrary.FClamp` (+ 0.12 (* (- 0.52 remain) 1.52)) 0.0 0.499) charging))
  (bind rise (`KismetMathLibrary.FClamp` (* (- 0.52 remain) 22.0) 0.0 1.0))
  (bind settle (`KismetMathLibrary.FClamp` (* (+ remain 0.16) 6.25) 0.0 1.0))
  ; Strike is a full-body clip. Blend just its reach into the jump, preserving
  ; the airborne silhouette and scaling out the baked pelvis travel to match.
  (bind airClock (- 0.30 (`self.AirClaw`)))
  (bind airExtend (`KismetMathLibrary.FClamp` (* airClock 19.0) 0.0 1.0))
  (bind airRetract (`KismetMathLibrary.FClamp` (* 8.0 (`self.AirClaw`)) 0.0 1.0))
  (bind airMix (* 0.56 airExtend airRetract settle))
  (bind upCurve (`KismetMathLibrary.FClamp` (* (- 0.492 remain) 5.8) 0.0 1.0))
  (bind downCurve (`KismetMathLibrary.FClamp` (* (- remain 0.096) 6.1) 0.0 1.0))
  (bind offset (* -67.0 upCurve downCurve (- 1.0 airMix)))
  (`SceneComponent.K2_SetRelativeLocation` (`self.Heading`) (`KismetMathLibrary.MakeVector` 0.0 0.0 offset) false false)
  (bind pawclock (- 0.50 (`self.PawLeft`)))
  (bind extend (`KismetMathLibrary.FClamp` (* pawclock 15.0) 0.0 1.0))
  (bind retract (`KismetMathLibrary.FClamp` (* 8.0 (`self.PawLeft`)) 0.0 1.0))
"""
    def drive(name,value,smooth=0):
        nonlocal driver
        prop='`/Game/Trail/Tabby/ABP_Tabby.'+name+'`'
        if smooth:
            value=f'(`KismetMathLibrary.FInterpTo` ({prop} anim) {value} dt {smooth}.0)'
        driver+=f'  (set {prop} anim {value})\n'
    def weight(condition):
        return f'(`KismetMathLibrary.SelectFloat` 1.0 0.0 {condition})'
    drive('Rest','restAlpha',7)
    drive('Stride',weight('(and gait fast)'),16)
    drive('Walking',weight('gait'),16)
    drive('Pace','groundRate',12)
    drive('Creep','(`KismetMathLibrary.SelectFloat` 0.43 0.0 slow)',11)
    drive('Launch','windup')
    drive('Landing','(`KismetMathLibrary.FClamp` (* (- 0.27 remain) 1.36) 0.0 0.665)')
    drive('Descent','(`KismetMathLibrary.SelectFloat` 0.0 (`KismetMathLibrary.FClamp` (* (- 0.29 remain) 22.0) 0.0 1.0) charging)')
    drive('Flight','(`KismetMathLibrary.SelectFloat` crouch (* rise settle) charging)')
    drive('PawTime','(`KismetMathLibrary.FClamp` (`KismetMathLibrary.SelectFloat` (+ 0.198 (* 1.23 airClock)) (* pawclock 1.53) (> airMix 0.0)) 0.0 0.766)')
    drive('PawMix','(`KismetMathLibrary.FMax` airMix (* extend retract))')
    drive('RightPaw','(`self.PawSide`)')
    drive('Dazed',weight('stunned'),13)
    return s[:idx]+driver+s[idx:]
