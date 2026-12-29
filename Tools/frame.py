"""Stage a useful perspective view for level editing. Run in a full editor."""
import unreal as u
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
target='/Game/Meadow/Maps/L_Bramblebrook'
if not ed.get_editor_world().get_path_name().startswith(target+'.'):
    assert level.load_level(target)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
actors.select_nothing()
ed.set_level_viewport_camera_info(u.Vector(-869,-60,799),u.Rotator(pitch=-38,yaw=0,roll=0))
u.log('MEADOW edit camera '+str(ed.get_level_viewport_camera_info()))
assert level.save_current_level()
u.log('MEADOW viewport saved')
