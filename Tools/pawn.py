"""Build the playable courier Pawn in an editor Python session, UE 5.9."""
import unreal as u

BASE = '/Game/Meadow'
PATH = BASE + '/BP_Courier'
MPC = BASE + '/Materials/MPC_Valley.MPC_Valley'
E = u.EditorAssetLibrary
B = u.BlueprintEditorLibrary
F = u.SubobjectDataBlueprintFunctionLibrary


def event_graph():
    return """(event `Key|N`
  (:`Pressed`
    (bind currentDusk (`KismetMaterialLibrary.GetScalarParameterValue` "@MPC@" "DuskTarget"))
    (`KismetMaterialLibrary.SetScalarParameterValue` "@MPC@" "DuskTarget" (- 1.0 currentDusk))))
(event `Key|F`
  (:`Pressed`
    (bind currentSnow (`KismetMaterialLibrary.GetScalarParameterValue` "@MPC@" "SnowTarget"))
    (`KismetMaterialLibrary.SetScalarParameterValue` "@MPC@" "SnowTarget" (- 1.0 currentSnow))))
(event `self.ReceiveBeginPlay`
  ; Optional standalone smoke test, enabled only with -MeadowVerify
  (bind args (`KismetSystemLibrary.GetCommandLine`))
  (if (`KismetSystemLibrary.ParseParam` args "ValleyTwilight")
    (`KismetMaterialLibrary.SetScalarParameterValue` "@MPC@" "DuskTarget" 1.0)
    (`KismetMaterialLibrary.SetScalarParameterValue` "@MPC@" "SnowTarget" 1.0))
  (if (`KismetSystemLibrary.ParseParam` args "MeadowVerify")
    (`KismetSystemLibrary.Delay` 3.5)
    (`KismetSystemLibrary.PrintString` "MeadowVerify: west bank" false true)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot")
    (`KismetSystemLibrary.Delay` 0.2)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key D 1")
    (`KismetSystemLibrary.Delay` 0.84)
    (`KismetSystemLibrary.PrintString` "MeadowVerify: bridge" false true)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot")
    (`KismetSystemLibrary.Delay` 0.88)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key D")
    (`KismetSystemLibrary.PrintString` "MeadowVerify: east bank" false true)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot")
    (`KismetSystemLibrary.Delay` 0.48)
    (`KismetSystemLibrary.ExecuteConsoleCommand` "Quit")))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  ; Direction keys
  (bind pc (`GameplayStatics.GetPlayerController` 0))
  (bind north (or (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "W")) (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "Up"))))
  (bind south (or (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "S")) (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "Down"))))
  (bind east (or (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "D")) (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "Right"))))
  (bind west (or (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "A")) (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "Left"))))
  (bind dx (- (`KismetMathLibrary.SelectFloat` 1.0 0.0 north) (`KismetMathLibrary.SelectFloat` 1.0 0.0 south)))
  (bind dy (- (`KismetMathLibrary.SelectFloat` 1.0 0.0 east) (`KismetMathLibrary.SelectFloat` 1.0 0.0 west)))
  (bind moving (or (!= dx 0.0) (!= dy 0.0)))
  ; Crossing at the footbridge
  (bind stride (* DeltaSeconds (`KismetMathLibrary.SelectFloat` 212.132 300.0 (and (!= dx 0.0) (!= dy 0.0)))))
  (bind pos (`self.K2_GetActorLocation`))
  (bind onBridge (< (`KismetMathLibrary.Abs` (.y pos)) 210.0))
  (bind besideFence (or (> (`KismetMathLibrary.Abs` (.y pos)) 465.0) (< (`KismetMathLibrary.Abs` (+ (.y pos) 316.0)) 64.0)))
  (bind atSteps (< (`KismetMathLibrary.Abs` (- (.y pos) 465.0)) 105.0))
  (bind backLimit (`KismetMathLibrary.SelectFloat` -120.0 -390.0 besideFence))
  (bind frontLimit (`KismetMathLibrary.SelectFloat` 115.0 190.0 atSteps))
  (bind trialX (`KismetMathLibrary.FClamp` (+ (.x pos) (* stride dx)) backLimit frontLimit))
  (bind newX (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.FClamp` trialX -68.0 68.0) trialX onBridge))
  (bind landOnly (> (`KismetMathLibrary.Abs` newX) 68.0))
  (bind trialY (`KismetMathLibrary.FClamp` (+ (.y pos) (* stride dy)) -725.0 720.0))
  (bind limitY (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.FMax` trialY 210.0) (`KismetMathLibrary.FMin` trialY -210.0) (> (.y pos) 0.0)))
  (bind bankY (`KismetMathLibrary.SelectFloat` limitY trialY landOnly))
  ; Slide along prop boundaries without popping to the opposite side
  (bind sideFence (or (> (`KismetMathLibrary.Abs` bankY) 465.0) (< (`KismetMathLibrary.Abs` (+ bankY 316.0)) 64.0)))
  (bind sideSteps (< (`KismetMathLibrary.Abs` (- bankY 465.0)) 105.0))
  (bind blocked (or (and sideFence (< newX -120.0)) (and sideSteps (> newX 115.0))))
  (bind newY (`KismetMathLibrary.SelectFloat` (.y pos) bankY blocked))
  (bind slope (/ newY 215.0))
  (bind deck (`KismetMathLibrary.FMax` 0.0 (- 38.0 (* 30.0 slope slope))))
  (bind newZ (`KismetMathLibrary.SelectFloat` deck 0.0 (< (`KismetMathLibrary.Abs` newY) 240.0)))
  (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` newX newY newZ) false false)
  ; Track the resolved pawn position at half speed, independent of deck height
  (bind resolved (`self.K2_GetActorLocation`))
  (bind cameraX (- -2200.0 (* 0.5 (.x resolved))))
  (bind cameraY (* -0.58 (.y resolved)))
  (bind cameraZ (- 1555.0 (.z resolved)))
  (`SceneComponent.K2_SetRelativeLocation` (`self.MeadowCamera`) (`KismetMathLibrary.MakeVector` cameraX cameraY cameraZ) false false)
  ; Face movement while keeping the camera axis fixed
  (bind rig (`self.Heading`))
  (bind yaw (`KismetMathLibrary.DegAtan2` (- dy) (- dx)))
  (bind target (`KismetMathLibrary.MakeRotator` 0.0 0.0 yaw))
  (if moving
    (`SceneComponent.K2_SetRelativeRotation` rig (`KismetMathLibrary.RInterpTo` (`SceneComponent.K2_GetComponentRotation` rig) target DeltaSeconds 16.0) false false))
  ; Two alternating steps and a cushioned bounce
  (bind t (`KismetSystemLibrary.GetGameTimeInSeconds`))
  (bind swing (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.Sin` (* t 15.5)) 0.0 moving))
  (bind bobby (`KismetMathLibrary.SelectFloat` (* 4.2 (`KismetMathLibrary.Abs` swing)) (* 1.4 (`KismetMathLibrary.Sin` (* t 3.4))) moving))
  (`SceneComponent.K2_SetRelativeLocation` (`self.CourierBody`) (`KismetMathLibrary.MakeVector` 0.0 0.0 bobby) false false)
  (bind lift (`KismetMathLibrary.SelectFloat` (* 10.0 (`KismetMathLibrary.Sin` (+ 1.57 (* t 15.5)))) 0.0 moving))
  (`SceneComponent.K2_SetRelativeLocation` (`self.CourierLeft`) (`KismetMathLibrary.MakeVector` (* -12.0 swing) 0.0 (`KismetMathLibrary.FMax` 0.0 lift)) false false)
  (`SceneComponent.K2_SetRelativeLocation` (`self.CourierRight`) (`KismetMathLibrary.MakeVector` (* 12.0 swing) 0.0 (`KismetMathLibrary.FMax` 0.0 (- lift))) false false)
  ; The soles sit 17 cm each side of the component pivot and 5 cm forward
  (bind leftPoint (`KismetMathLibrary.TransformLocation` (`SceneComponent.K2_GetComponentToWorld` (`self.CourierLeft`)) (-5.0 -17.0 0.0)))
  (bind rightPoint (`KismetMathLibrary.TransformLocation` (`SceneComponent.K2_GetComponentToWorld` (`self.CourierRight`)) (-5.0 17.0 0.0)))
  (bind weightL (`KismetMathLibrary.FClamp` (- 1.0 (* 0.14 lift)) 0.0 1.0))
  (bind weightR (`KismetMathLibrary.FClamp` (+ 1.0 (* 0.14 lift)) 0.0 1.0))
  (`KismetMaterialLibrary.SetVectorParameterValue` "@MPC@" "LeftBoot" (`KismetMathLibrary.MakeColor` (.x leftPoint) (.y leftPoint) weightL 1.0))
  (`KismetMaterialLibrary.SetVectorParameterValue` "@MPC@" "RightBoot" (`KismetMathLibrary.MakeColor` (.x rightPoint) (.y rightPoint) weightR 1.0))
  ; Weather interpolation, independent targets
  (bind night (`KismetMaterialLibrary.GetScalarParameterValue` "@MPC@" "Night"))
  (bind duskTarget (`KismetMaterialLibrary.GetScalarParameterValue` "@MPC@" "DuskTarget"))
  (`KismetMaterialLibrary.SetScalarParameterValue` "@MPC@" "Night" (`KismetMathLibrary.FInterpTo` night duskTarget DeltaSeconds 1.6))
  (bind snow (`KismetMaterialLibrary.GetScalarParameterValue` "@MPC@" "Snow"))
  (bind snowTarget (`KismetMaterialLibrary.GetScalarParameterValue` "@MPC@" "SnowTarget"))
  (`KismetMaterialLibrary.SetScalarParameterValue` "@MPC@" "Snow" (`KismetMathLibrary.FInterpTo` snow snowTarget DeltaSeconds 1.6)))""".replace("@MPC@", MPC)


def build():
    if E.does_asset_exist(PATH):
        bp = u.load_asset(PATH)
    else:
        factory = u.BlueprintFactory()
        factory.set_editor_property('parent_class', u.Pawn)
        bp = u.AssetToolsHelpers.get_asset_tools().create_asset('BP_Courier', BASE, u.Blueprint, factory)
    ss = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    handles = ss.k2_gather_subobject_data_for_blueprint(bp)
    named = {str(F.get_variable_name(F.get_data(h))): h for h in handles}
    root = next((h for h in handles if F.is_root_component(F.get_data(h))), handles[0])
    u.log('COURIER components ' + str(named.keys()))

    def component(name, cls, parent):
        if name not in named:
            params = u.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp)
            handle, reason = ss.add_new_subobject(params)
            if not F.is_handle_valid(handle):
                raise RuntimeError(f'{name} {reason}')
            if not ss.rename_subobject(handle, name):
                raise RuntimeError('Cannot name subobject ' + name)
            named[name] = handle
        data = F.get_data(named[name])
        obj = F.get_object_for_blueprint(data, bp)
        u.log(f'COURIER {name} {obj}')
        return obj

    component('Heading', u.SceneComponent, root)
    camera = component('MeadowCamera', u.CameraComponent, root)
    camera.set_editor_properties(dict(
        relative_location=u.Vector(-2200,170,1555), relative_rotation=u.Rotator(pitch=-32.4,yaw=0,roll=0),
        projection_mode=u.CameraProjectionMode.ORTHOGRAPHIC, ortho_width=1850,
        auto_calculate_ortho_planes=False, update_ortho_planes=False,
        ortho_near_clip_plane=5, ortho_far_clip_plane=6800,
        use_pawn_control_rotation=False, absolute_rotation=True, auto_activate=True,
        constrain_aspect_ratio=True, aspect_ratio=16.0/9))
    for name in ['CourierBody', 'CourierLeft', 'CourierRight']:
        mesh = component(name, u.StaticMeshComponent, named['Heading'])
        mesh.set_mobility(u.ComponentMobility.MOVABLE)
        mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        path = BASE + '/Meshes/SM_' + name
        if E.does_asset_exist(path):
            mesh.set_static_mesh(u.load_asset(path))
    B.compile_blueprint(bp)
    tool = u.get_default_object(u.BlueprintDslToolset)
    result = tool.call_method('Write', (bp.get_path_name(), event_graph(),'EventGraph'))
    u.log('COURIER written '+str(result))
    B.compile_blueprint(bp)
    cls = B.generated_class(bp)
    cdo = u.get_default_object(cls)
    cdo.set_editor_property('auto_possess_player', u.AutoReceiveInput.PLAYER0)
    if not E.save_loaded_asset(bp,False):
        raise RuntimeError('Courier save failed')
    for h in ss.k2_gather_subobject_data_for_blueprint(bp):
        data = F.get_data(h)
        if F.is_component(data):
            obj = F.get_object_for_blueprint(data, bp)
            parent_name = F.get_variable_name(F.get_data(F.get_parent_handle(data)))
            u.log('COURIER hierarchy %s parent=%s' % (F.get_variable_name(data),parent_name))
            if isinstance(obj,u.CameraComponent):
                u.log('COURIER lens %s %s %s' % (obj.relative_location,obj.relative_rotation,obj.ortho_width))
                u.log('COURIER clipping auto=%s update=%s near=%s far=%s' % (obj.auto_calculate_ortho_planes,obj.update_ortho_planes,obj.ortho_near_clip_plane,obj.ortho_far_clip_plane))
            if isinstance(obj,u.StaticMeshComponent):
                u.log('COURIER mesh %s' % obj.static_mesh)
    u.log('COURIER SAVED '+str(cls))
    return cls


if __name__ == '__main__':
    build()
