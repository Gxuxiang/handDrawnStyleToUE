"""Generate the playable kitten and its animated components with UE 5.9."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pawn import u, E, B, F, MPC, event_graph as courier

import tabby, hunt, field_notes, flight, chapters, flock, chapter_playtest
BASE='/Game/Trail'
PATH=BASE+'/BP_Kitten'
# Butterfly anchors, including the flight height above the valley floor.
TARGETS=[(-45,-685,60),(32,-1180,170),(-302,-1720,267),(192,-2585,311),(345,-645,462),(266,681,545)]

def animation():
    lines=[]
    def move(name,x,y,z,space='Relative'):
        lines.append(f'(`SceneComponent.K2_Set{space}Location` (`self.{name}`) (`KismetMathLibrary.MakeVector` {x} {y} {z}) false false)')
    def turn(name,roll='0.0',pitch='0.0',yaw='0.0'):
        lines.append(f'(`SceneComponent.K2_SetRelativeRotation` (`self.{name}`) (`KismetMathLibrary.MakeRotator` {roll} {pitch} {yaw}) false false)')
    lines.extend(['(bind step (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.Sin` (* t 19.0)) 0.0 moving))',
                  '(bind bob (+ (* 85.0 leap) (* 3.0 (`KismetMathLibrary.Abs` step))))',
                  '(bind breathe (`KismetMathLibrary.Sin` (* t 3.4)))',
                  '@WINGS@',
                  '(bind hidden (or (== classic false) (or done (> (`self.SparkTime`) 0.82))))',
                  '(bind flutterZ (`KismetMathLibrary.SelectFloat` -1700.0 (`self.FlyZ`) hidden))',
                  '(bind flash (> (`self.SparkTime`) 0.32))'])
    lines.append('(bind linger (> (`self.ShotLeft`) 0.43))')
    move('MeadowCamera','-2200.0','0.0','(- (+ 1450.0 (`self.CameraFloor`)) (.z pos))')
    move('Heading','0.0','0.0','(* 3.0 (`KismetMathLibrary.Abs` step))')
    move('CatHead','(* -7.0 leap)','0.0','(* 1.6 breathe)')
    turn('CatHead','(* 3.0 breathe)')
    move('CatTail','41.0','0.0','42.0')
    turn('CatTail','0.0','(+ (* 8.0 breathe) (* -23.0 leap))','(* 18.0 (`KismetMathLibrary.Sin` (* t 4.5)))')
    for i,paw in enumerate(('FL','FR','BR','BL')):
        sign='1.0' if i%2 else '-1.0'
        reach='-19.0' if i<2 else '14.0'
        move('CatPaw'+paw,f'(+ (* {sign} 10.0 step) (* {reach} leap))','0.0',f'(+ (* 7.0 (`KismetMathLibrary.FMax` 0.0 (* {sign} step))) (* 5.0 leap))')
    move('Flutter','(`KismetMathLibrary.SelectFloat` flareX (`self.FlyX`) linger)','(`KismetMathLibrary.SelectFloat` flareY (`self.FlyY`) linger)','(`KismetMathLibrary.SelectFloat` flareZ flutterZ linger)','World')
    turn('WingL','flap')
    turn('WingR','(- flap)')
    lines.append('(bind landmark (and climb (and (== narrow false) (== done false))))')
    move('CatLanding','(`KismetMathLibrary.SelectFloat` endX (`self.RouteX`) aiming)',
         '(`KismetMathLibrary.SelectFloat` endY (`self.RouteY`) aiming)',
         '(`KismetMathLibrary.SelectFloat` endZ (`KismetMathLibrary.SelectFloat` (+ 6.0 (`self.StepZ`)) (`KismetMathLibrary.SelectFloat` 5.0 -1700.0 (and (and elevated (== advanced false)) (== hidden false))) landmark) aiming)','World')
    move('Halo','(`KismetMathLibrary.SelectFloat` flareX (`self.FlyX`) flash)','(`KismetMathLibrary.SelectFloat` flareY (`self.FlyY`) flash)','(`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` flareZ (+ (`self.BurstZ`) 130.0 (* -115.0 (`self.SparkTime`))) cinematic) flutterZ flash)','World')
    turn('Halo',yaw='(* 95.0 t)')
    move('WindBlades','530.0','2460.0','242.0','World')
    turn('WindBlades','(* t 27.0)')
    for name,off in [('LeftBoot','-16.0'),('RightBoot','16.0')]:
        lines.append(f'(`KismetMaterialLibrary.SetVectorParameterValue` "@MPC@" "{name}" (`KismetMathLibrary.MakeColor` (.x pos) (+ (.y pos) {off}) (- 1.0 leap) 1.0))')
    return '\n  '.join(lines)

def event_graph():
    old=courier()
    s=old[:old.index('(event `self.ReceiveBeginPlay`')]+Path(__file__).with_name('Chase.dsl').read_text(encoding='utf-8-sig')
    for axis,key in enumerate(('X','Y','Z')):
        value=str(float(TARGETS[-1][axis]))
        for i in reversed(range(len(TARGETS)-1)):
            value=f'(`KismetMathLibrary.SelectFloat` {float(TARGETS[i][axis])} {value} (< (`self.TagCount`) {i}.5))'
        s=s.replace('@TARGET'+key+'@',value)
    s=s.replace('@SURFACE@',hunt.surface('endX','endY'))
    s=s.replace('@ROOFKEYS@',hunt.keyboard(roof=True))
    s=s.replace('@SCATTER@',flock.scatter()).replace('@FLIGHT@',flock.tick()).replace('@CAPTURE@',flock.capture())
    s=s.replace('@ROUND@',chapters.clear_round()+flock.reset()).replace('@FOCUS@',chapters.focus())
    s=s.replace('@BEGINCHAPTERS@',chapters.begin()).replace('@PANEL@',chapters.panel()).replace('@PLAYTEST@',chapter_playtest.tests())
    s=s.replace('@FEEDBACK@',chapters.feedback()+flock.sense()).replace('@VICTORY@',chapters.complete()).replace('@SAVE@',field_notes.save())
    s=s.replace('@LOADNOTES@',field_notes.initialize()).replace('@UNLOCK@',field_notes.unlock())
    s=s.replace('@BOOK@',field_notes.input_tick()).replace('@MAPINPUT@',chapters.navigation()+chapter_playtest.tour()).replace('@CHECKNOTES@',field_notes.checks()).replace('@TOUR@',field_notes.victory_check())
    s=s.replace('@ROUTE@',hunt.route())
    s=s.replace('@HINT@',hunt.hints()).replace('@SOLVE@',hunt.solve()).replace('@KEYS@',hunt.keyboard()).replace('@LEAPCHECK@',hunt.keyboard(True))
    return (s.replace('@WEATHER@',old[old.index('  ; Weather interpolation'):].strip()[:-1])
            .replace('@ANIMATION@',animation()).replace('@WINGS@',flight.wings()).replace('@MPC@',MPC)
            .replace('@CHASE@',BASE+'/Materials/MPC_Chase.MPC_Chase'))


def build():
    field_notes.make_save_class()
    if E.does_asset_exist(PATH):
        bp = u.load_asset(PATH)
    else:
        factory = u.BlueprintFactory()
        factory.set_editor_property('parent_class', u.Pawn)
        bp = u.AssetToolsHelpers.get_asset_tools().create_asset('BP_Kitten', BASE, u.Blueprint, factory)
        for typ,names in [('double','TagCount Airtime SparkTime LastMiss RunTime FlyX FlyY LeapX LeapY BurstX BurstY'),('bool','TryPounce RestartTrail TestRun ClockStarted ScoredLeap')]:
            for name in names.split():
                assert B.add_member_variable(bp,name,B.get_basic_type_by_name(typ)), name
    hunt.members(bp)
    ss = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    handles = ss.k2_gather_subobject_data_for_blueprint(bp)
    named = {str(F.get_variable_name(F.get_data(h))): h for h in handles}
    root = next((h for h in handles if F.is_root_component(F.get_data(h))), handles[0])
    u.log('KITTEN components ' + str(named.keys()))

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
        u.log(f'KITTEN {name} {obj}')
        return obj

    component('Heading', u.SceneComponent, root)
    camera = component('MeadowCamera', u.CameraComponent, root)
    camera.set_editor_properties(dict(
        relative_location=u.Vector(-2200,0,1450), relative_rotation=u.Rotator(pitch=-32.4,yaw=0,roll=0),
        projection_mode=u.CameraProjectionMode.ORTHOGRAPHIC, ortho_width=1480,
        auto_calculate_ortho_planes=False, update_ortho_planes=False,
        ortho_near_clip_plane=5, ortho_far_clip_plane=6800,
        use_pawn_control_rotation=False, absolute_rotation=True, auto_activate=True,
        constrain_aspect_ratio=True, aspect_ratio=16.0/9))
    component('Flutter',u.SceneComponent,root)
    bundled=tabby.installed()
    if bundled:tabby.rig(bp,named,component)
    for name in 'CatBody CatPawFL CatPawFR CatPawBL CatPawBR CatHead CatTail Butterfly WingL WingR CatLanding Halo WindBlades'.split():
        if bundled and name.startswith('Cat') and name!='CatLanding':
            if name in named:
                # Retire only the original loose mesh parts. Keep the rest of this Pawn intact.
                old=component(name,u.StaticMeshComponent,named['Heading'])
                old.set_static_mesh(None)
            continue
        parent = root if name in ('CatLanding','Halo','WindBlades') else named['Heading' if name.startswith('Cat') else 'Flutter']
        mesh = component(name, u.StaticMeshComponent, parent)
        if name in ('Halo','CatLanding'):mesh.set_editor_property('cast_shadow',False)
        if name=='CatTail':mesh.set_editor_property('relative_location',u.Vector(41,0,42))
        if name=='WindBlades':mesh.set_editor_property('relative_location',u.Vector(530,2915,242))
        mesh.set_mobility(u.ComponentMobility.MOVABLE)
        mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        path = BASE + '/Meshes/SM_' + name + ('01' if name in ('WingL','WingR') else '')
        if E.does_asset_exist(path):
            mesh.set_static_mesh(u.load_asset(path))
    flock.rig(u,component,named,root)
    B.compile_blueprint(bp)
    tool = u.get_default_object(u.BlueprintDslToolset)
    result = tool.call_method('Write', (bp.get_path_name(), tabby.adapt(event_graph()) if bundled else event_graph(),'EventGraph'))
    u.log('MEOW written '+str(result)[:70])
    B.compile_blueprint(bp)
    cls = B.generated_class(bp)
    cdo = u.get_default_object(cls)
    cdo.set_editor_property('auto_possess_player', u.AutoReceiveInput.PLAYER0)
    if not E.save_loaded_asset(bp,False):
        raise RuntimeError('Kitten save failed')
    for h in ss.k2_gather_subobject_data_for_blueprint(bp):
        data = F.get_data(h)
        if F.is_component(data):
            obj = F.get_object_for_blueprint(data, bp)
            parent_name = F.get_variable_name(F.get_data(F.get_parent_handle(data)))
            u.log('KITTEN hierarchy %s parent=%s' % (F.get_variable_name(data),parent_name))
            if isinstance(obj,u.CameraComponent):
                u.log('KITTEN lens %s %s %s' % (obj.relative_location,obj.relative_rotation,obj.ortho_width))
                u.log('KITTEN clipping auto=%s update=%s near=%s far=%s' % (obj.auto_calculate_ortho_planes,obj.update_ortho_planes,obj.ortho_near_clip_plane,obj.ortho_far_clip_plane))
            if isinstance(obj,u.StaticMeshComponent):
                u.log('KITTEN mesh %s' % obj.static_mesh)
    u.log('KITTEN SAVED '+str(cls))
    return cls


if __name__ == '__main__':
    build()
