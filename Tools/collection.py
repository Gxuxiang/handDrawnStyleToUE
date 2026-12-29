import unreal as u
path='/Game/Meadow/Materials'
lib=u.EditorAssetLibrary
if not lib.does_asset_exist(path+'/MPC_Valley'):
    m=u.AssetToolsHelpers.get_asset_tools().create_asset('MPC_Valley',path,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
    def scalar(n,v):
        ob=u.CollectionScalarParameter()
        ob.set_editor_property('parameter_name',n)
        ob.set_editor_property('default_value',v)
        return ob
    def vector(n,v):
        ob=u.CollectionVectorParameter()
        ob.set_editor_property('parameter_name',n)
        ob.set_editor_property('default_value',u.LinearColor(*v))
        return ob
    m.set_editor_property('scalar_parameters',[scalar(k,0) for k in ['Night','DuskTarget','Snow','SnowTarget']])
    m.set_editor_property('vector_parameters',[vector('LeftBoot',(5000,5000,0,0)),vector('RightBoot',(5000,5000,0,0))])
    assert lib.save_loaded_asset(m,False)
    u.log('MEADOW COLLECTION COMPLETE')
