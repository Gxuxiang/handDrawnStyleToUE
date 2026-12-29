"""Build an AnimGraph for the local Stylized Creatures cat. No animation assets are changed."""
import unreal as u
B=u.BlueprintEditorLibrary
E=u.EditorAssetLibrary
OUT='/Game/Trail/Tabby'
PACK='/Game/StylizedCreaturesBundle'
name='ABP_Tabby'
path=OUT+'/'+name
if E.does_asset_exist(path):
    abp=u.load_asset(path)
else:
    factory=u.AnimBlueprintFactory()
    factory.set_editor_property('target_skeleton',u.load_asset(PACK+'/Meshes/Cat/SKEL_Cat'))
    factory.set_editor_property('parent_class',u.AnimInstance)
    abp=u.AssetToolsHelpers.get_asset_tools().create_asset(name,OUT,u.AnimBlueprint,factory)
    for k in ['Stride','Rest','Launch','Landing','Flight','Descent']:
        assert B.add_member_variable(abp,k,B.get_basic_type_by_name('float')),k
B.compile_blueprint(abp)
defaults=u.get_default_object(B.generated_class(abp))
for k in 'Walking Pace Creep PawTime PawMix RightPaw Dazed'.split():
    try: defaults.get_editor_property(k)
    except Exception: assert B.add_member_variable(abp,k,B.get_basic_type_by_name('float')),k
B.compile_blueprint(abp)
def clip(key):
    n='A_Cat_'+key
    return '"'+PACK+'/Animations/Cat/'+n+'.'+n+'"'
graph=f"""(animgraph `AnimGraph`
 (bind Breathe (`SequencePlayer` :`Sequence` {clip("idle")} :`PlayRate` 0.82))
 (bind LookAround (`SequencePlayer` :`Sequence` {clip("Idle01")} :`PlayRate` 0.78))
 (bind Idle (`TwoWayBlend` :`A` Breathe :`B` LookAround :`Alpha` (`self.Rest`)))
 (bind Sprint (`SequencePlayer` :`Sequence` {clip("Run_Forward")} :`PlayRate` 1.23))
 (bind Walk (`SequencePlayer` :`Sequence` {clip("Walk_Forward")} :`PlayRate` (`self.Pace`)))
 (bind Low (`SequenceEvaluator` :`Sequence` {clip("Jump_Start")} :`ExplicitTime` 0.115 :`bShouldLoop` false))
 (bind Stalk (`TwoWayBlend` :`A` Walk :`B` Low :`Alpha` (`self.Creep`)))
 (bind Lope (`TwoWayBlend` :`A` Idle :`B` Stalk :`Alpha` (`self.Walking`)))
 (bind Ground (`TwoWayBlend` :`A` Lope :`B` Sprint :`Alpha` (`self.Stride`)))
 (bind Up (`SequenceEvaluator` :`Sequence` {clip("Jump_Start")} :`ExplicitTime` (`self.Launch`) :`bShouldLoop` false))
 (bind Down (`SequenceEvaluator` :`Sequence` {clip("Jump_End")} :`ExplicitTime` (`self.Landing`) :`bShouldLoop` false))
 (bind Pounce (`TwoWayBlend` :`A` Up :`B` Down :`Alpha` (`self.Descent`)))
 (bind Pose (`TwoWayBlend` :`A` Ground :`B` Pounce :`Alpha` (`self.Flight`)))
 (bind Left (`SequenceEvaluator` :`Sequence` {clip("Combat_Unarmed_Attack")} :`ExplicitTime` (`self.PawTime`) :`bShouldLoop` false))
 (bind Right (`SequenceEvaluator` :`Sequence` {clip("Combat_Unarmed_Attack01")} :`ExplicitTime` (`self.PawTime`) :`bShouldLoop` false))
 (bind Strike (`TwoWayBlend` :`A` Left :`B` Right :`Alpha` (`self.RightPaw`)))
 (bind Active (`TwoWayBlend` :`A` Pose :`B` Strike :`Alpha` (`self.PawMix`)))
 (bind Dizzy (`SequencePlayer` :`Sequence` {clip("Combat_Stun")} :`PlayRate` 1.4))
 (bind FinalPose (`TwoWayBlend` :`A` Active :`B` Dizzy :`Alpha` (`self.Dazed`)))
 (bind Output (`Root` :`Result` FinalPose)))"""
tool=u.get_default_object(u.AnimBlueprintDslToolset)
result=tool.call_method('Write',(abp.get_path_name(),graph,''))
u.log('MEOW AnimGraph '+str(result)[:180])
B.compile_blueprint(abp)
assert E.save_loaded_asset(abp,False)
