"""Generate the sample map and stage the independently editable meshes."""
import unreal as u
import math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import lib,base,kind,setp,save
stage=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
map_path='/Game/Trail/Maps/L_ButterflyTrail'
def spawn(cls,label,folder,loc=(0,0,0),pitch=0,yaw=0):
    ob=actors.spawn_actor_from_class(cls,u.Vector(*loc),u.Rotator(pitch=pitch,yaw=yaw,roll=0))
    assert ob, label
    ob.set_actor_label(label)
    ob.set_folder_path(folder)
    ob.set_editor_property('tags',['ButterflyTrail'])
    return ob
if lib.does_asset_exist(map_path):
    assert stage.load_level(map_path)
    if '-Restage' not in u.SystemLibrary.get_command_line():
        raise RuntimeError('Existing map. Use -Restage only to regenerate demo actors in a backup copy.')
    for ob in actors.get_all_level_actors():
        if ob.actor_has_tag('ButterflyTrail'):actors.destroy_actor(ob)
else:assert stage.new_level(map_path,False)
for asset in lib.list_assets('/Game/Trail/Meshes')+[base+'/Meshes/SM_'+name for name in ('Posthouse','PostSign','Belfry','Bridge','Fence')]:
    mesh=lib.load_asset(asset)
    name=mesh.get_name()[3:]
    if name.startswith(('Cat','Wing','Halo','Butterfly','WindBlades')):continue
    family=kind(name)
    folder={'Grass':'Planting/Flowers and grasses','Canopy':'Planting/Orchard','Paint':'Post village','Atelier':'Post village','Meadow':'Landscape','Stream':'Landscape','Motes':'Light and air','Snowfall':'Light and air'}[family]
    if name in ('Earth','Pebbles','RiverStones','Reeds'):folder='Landscape'
    ob=spawn(u.StaticMeshActor,name,folder)
    comp=ob.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    if family in ('Motes','Grass','Stream','Snowfall'):setp(comp,cast_shadow=False)
    if family=='Snowfall':setp(comp,bounds_scale=2.0)
    if family in ('Grass','Canopy','Motes'):setp(comp,bounds_scale=1.15)
    u.log('MEADOW placed '+name)
spawn(u.PlayerStart,'Fallback start','Player',(0,-330,96))
hero=spawn(lib.load_blueprint_class('/Game/Trail/BP_Kitten'),'Clover - kitten','Player',(0,-455,0))
hero.set_editor_property('auto_possess_player',u.AutoReceiveInput.PLAYER0)
sun=spawn(u.DirectionalLight,'Apricot sun','Light and air',(0,0,750))
sky=spawn(u.DirectionalLight,'Blue bounce','Light and air',(0,0,620),-42,18)
post=spawn(u.PostProcessVolume,'Afternoon grade','Light and air',(0,0,25))

from grade import afternoon
ink=lib.load_asset(base+'/Materials/M_TrailInk')
assert ink
afternoon(sun,sky,post,ink)
assert stage.save_current_level()
u.log('MEADOW LEVEL COMPLETE')
