"""Install the shared obstacle mesh once, leaving other level edits in place."""
import sys,unreal as u
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
if not all(k in u.SystemLibrary.get_command_line() for k in ['-Trail','-Hunt']):
    raise RuntimeError('Use -Trail -Hunt for the boulder build')
import bake
lib=u.EditorAssetLibrary
mesh=lib.load_asset('/Game/Trail/Meshes/SM_HuntRocks')
assert mesh
mesh.set_material(0,lib.load_asset('/Game/Meadow/Materials/M_Paint'))
assert lib.save_loaded_asset(mesh,False)
stage=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert stage.load_level('/Game/Trail/Maps/L_ButterflyTrail')
stone=next((a for a in actors.get_all_level_actors() if a.get_actor_label()=='HuntRocks'),None)
if stone is None:
    stone=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
    stone.set_actor_label('HuntRocks')
    stone.set_folder_path('Landscape')
    stone.set_editor_property('tags',['ButterflyTrail'])
stone.static_mesh_component.set_static_mesh(mesh)
stone.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for actor in actors.get_all_level_actors():
    if actor.get_actor_label()=='Apricot sun':
        actor.get_component_by_class(u.DirectionalLightComponent).set_editor_property('forward_shading_priority',1)
        u.log('MEOW sun priority set')
assert stage.save_current_level()
u.log('MEOW obstacles staged')
