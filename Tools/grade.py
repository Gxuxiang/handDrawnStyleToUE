'Adjust only the authored light rig and volume in an existing level.'
import sys,unreal as u
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import setp
from finish import finish

def afternoon(sun,sky,post,paper=None):
    sun.set_actor_rotation(u.Rotator(pitch=-33,yaw=-115,roll=0),False)
    light=sun.get_component_by_class(u.DirectionalLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_intensity(4.32)
    light.set_light_color(u.LinearColor(1,.818,.559,1))
    setp(light,forward_shading_priority=1,light_source_angle=6.2,dynamic_shadow_distance_movable_light=6000,
         dynamic_shadow_cascades=4,shadow_bias=.45)
    fill=sky.get_component_by_class(u.DirectionalLightComponent)
    fill.set_mobility(u.ComponentMobility.MOVABLE)
    fill.set_intensity(.54)
    fill.set_light_color(u.LinearColor(.64,.81,1,1))
    setp(fill,cast_shadows=False)
    pp=post.get_editor_property('settings')
    def setting(key,value):
        pp.set_editor_property('override_'+key,True)
        pp.set_editor_property(key,value)
    setting('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL)
    setting('auto_exposure_apply_physical_camera_exposure',False)
    setting('auto_exposure_bias',0.)
    setting('bloom_intensity',1.21)
    setting('bloom_threshold',.62)
    setting('motion_blur_amount',0.)
    setting('vignette_intensity',.19)
    setting('color_saturation',u.Vector4(1,1,1,1.008))
    setting('color_offset',u.Vector4(.018,.015,.028,0))
    setting('color_contrast',u.Vector4(1,1,1,.944))
    if paper is None:paper=finish()
    stack=pp.get_editor_property('weighted_blendables')
    others=[slot for slot in stack.get_editor_property('array') if slot.get_editor_property('object')!=paper]
    stack.set_editor_property('array',others+[setp(u.WeightedBlendable(),weight=1.,object=paper)])
    pp.set_editor_property('weighted_blendables',stack)
    setp(post,unbound=True,settings=pp)

if __name__=='__main__':
    stage=u.get_editor_subsystem(u.LevelEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    assert stage.load_level('/Game/Meadow/Maps/L_Bramblebrook')
    index={a.get_actor_label():a for a in actors.get_all_level_actors() if a.actor_has_tag('BramblebrookDemo')}
    afternoon(index['Apricot sun'],index['Blue bounce'],index['Afternoon grade'])
    assert stage.save_current_level()
    u.log('MEADOW GRADE COMPLETE')
