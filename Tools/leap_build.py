"""UE 5.9 commandlet. Build only /Game/Leap and its hand-painted post-process.
Use -LeapArt, -LeapStone, -LeapHUD, -LeapPawn or -LeapMap to regenerate just one part.
"""
import sys, math, struct
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import lib,root,tools,setp,save
from pawn import B,F
from leap_layout import LANES, DEPTH, WALLS, WALL_MPC
import tabby

BASE='/Game/Leap'
PAWN=BASE+'/BP_LeapCat'
LEVEL=BASE+'/L_HopGarden'
MPC=BASE+'/MPC_Leap'
PARAMS='Lesson Paws Arc HoneyA HoneyB'.split()

def art():
    for item in ['Rise1','Rise2','Rise3','Bumble','Buzz']:
        path=BASE+'/SM_'+item
        vs=list(struct.iter_unpack('<6f4B',(root/'Saved'/'Leap'/(item+'.mesh')).read_bytes()))
        geo=u.GeometryScriptSimpleMeshBuffers()
        geo.vertices=[u.Vector(*v[:3]) for v in vs]
        geo.normals=[u.Vector(*v[3:6]) for v in vs]
        geo.triangles=[u.IntVector(i,i+1,i+2) for i in range(0,len(vs),3)]
        geo.uv0=[u.Vector2D(float(i%3==1),float(i%3==2)) for i in range(len(vs))]
        geo.vertex_colors=[u.LinearColor(*(k/255. for k in v[6:])) for v in vs]
        dyn=u.DynamicMesh()
        u.GeometryScript_MeshEdits.append_buffers_to_mesh(dyn,geo)
        if lib.does_asset_exist(path):
            mesh=lib.load_asset(path)
            opt=u.GeometryScriptCopyMeshToAssetOptions()
            opt.enable_recompute_normals=False
            opt.enable_recompute_tangents=True
            _,result=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dyn,mesh,opt,u.GeometryScriptMeshWriteLOD())
        else:
            opt=u.GeometryScriptCreateNewStaticMeshAssetOptions()
            opt.enable_nanite=opt.enable_collision=opt.enable_recompute_normals=False
            opt.enable_recompute_tangents=True
            mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dyn,path,opt)
        assert mesh and 'FAILURE' not in str(result),path
        mat='M_Paint' if item.startswith('Rise') else 'M_Enamel'
        mesh.set_material(0,lib.load_asset('/Game/Meadow/Materials/'+mat))
        save(mesh)
        u.log('LEAP: created '+item)
    if not lib.does_asset_exist(MPC):
        m=tools.create_asset('MPC_Leap',BASE,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
        setp(m,vector_parameters=[setp(u.CollectionVectorParameter(),parameter_name=k,default_value=u.LinearColor(0,0,0,0)) for k in PARAMS])
        save(m)
    for file in (root/'Saved'/'Leap').glob('Hop*.wav'):
        task=setp(u.AssetImportTask(),filename=str(file),destination_path=BASE,automated=True,save=True,replace_existing=True)
        tools.import_asset_tasks([task])
        assert lib.does_asset_exist(BASE+'/'+file.stem)
    u.log('LEAP: art ready')

def stone_collection():
    if lib.does_asset_exist(WALL_MPC):
        return lib.load_asset(WALL_MPC)
    # Stone already uses Breeze. Give the practice map its own daytime paint
    # settings and aperture data within UE's two-collection material limit.
    m=tools.create_asset('MPC_LeapStone',BASE,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
    setp(m,scalar_parameters=[setp(u.CollectionScalarParameter(),parameter_name=k,default_value=0.) for k in ('Night','Snow')],
        vector_parameters=[setp(u.CollectionVectorParameter(),parameter_name=k,default_value=u.LinearColor(0,0,0,0))
                           for k in ('Body','Openings')])
    save(m)
    return m

def walls():
    from palette import edit
    path=BASE+'/M_LeapStone'
    collection=stone_collection()
    # The two towers of Rise2 share a primitive, so select by the masonry
    # footprint, never by object bounds or distance to the cat.
    channels=''.join(f"if (Masonry.y > {a-32}. && Masonry.y < {b+32}.) opening=Openings.{ch};\n"
                     for (_,a,b,_),ch in zip(WALLS,'xyzw'))
    code="float opening=0.;\n"+channels+"""
if (opening<=0.) return 1.;
float3 axis=Eye-Body.xyz;
float distanceToCat=max(length(axis),1.);
axis/=distanceToCat;
float3 delta=Masonry-Body.xyz;
float front=dot(delta,axis);
if (front<0. || front>=distanceToCat) return 1.;
// Project the opening onto the actual foreground surface. Grow it from
// the centre, with a narrow feather instead of dithering the entire wall.
float radius=length(delta-front*axis)*distanceToCat/(distanceToCat-front);
float outer=126.*opening;
float coverage=1.-smoothstep(.77*outer,outer,radius);
float noise=frac(52.982*frac(dot(floor(Parameters.SvPosition.xy),float2(.06711,.00584))));
return coverage>noise ? 0. : 1.;
"""
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
    else:
        mat=lib.duplicate_asset('/Game/Meadow/Materials/M_Paint',path)
    assert mat
    setp(mat,blend_mode=u.BlendMode.BLEND_MASKED)
    def node(cls,y,**args):
        return setp(edit.create_material_expression(mat,getattr(u,'MaterialExpression'+cls),-1350,y),**args)
    mask=edit.get_material_property_input_node(mat,u.MaterialProperty.MP_OPACITY_MASK)
    if mask and str(mask.get_editor_property('inputs')[-1].get_editor_property('input_name'))=='Openings':
        setp(mask,code=code)
    else:
        # Disconnect the old mask before swapping the inherited weather nodes.
        if mask:
            nodes=edit.get_inputs_for_material_expression(mat,mask)
            edit.delete_material_expression(mat,mask)
            for n in nodes:
                if n:edit.delete_material_expression(mat,n)
        # Swap both inherited references before notifying the shader compiler.
        weather=[]
        for pin in u.ObjectIterator(u.MaterialExpressionCollectionParameter):
            if pin.get_outer()!=mat:continue
            key=str(pin.get_editor_property('parameter_name'))
            if key in ('Snow','Night'):weather.append((pin,key))
        assert {k for _,k in weather}=={'Snow','Night'}
        for pin,_ in weather:
            pin.set_editor_property('collection',collection,notify_mode=u.PropertyAccessChangeNotifyMode.NEVER)
        for pin,key in weather:
            pin.set_editor_property('parameter_name',key,notify_mode=u.PropertyAccessChangeNotifyMode.ALWAYS)
        ins=dict(Masonry=node('WorldPosition',2200),Eye=node('CameraPositionWS',2370),
                 Body=node('CollectionParameter',2540,collection=collection,parameter_name='Body'),
                 Openings=node('CollectionParameter',2710,collection=collection,parameter_name='Openings'))
        mask=node('Custom',2890,description='Per-wall visibility around Clover',
            inputs=[setp(u.CustomInput(),input_name=k) for k in ins],output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,
            code=code)
        for k,v in ins.items():assert edit.connect_material_expressions(v,'',mask,k)
        assert edit.connect_material_property(mask,'',u.MaterialProperty.MP_OPACITY_MASK)
    errors=edit.recompile_material(mat)
    assert not errors,str(errors)
    save(mat)
    u.log('LEAP: stone ready')
    return mat

def hud():
    import leap_hud,finish
    m=lib.load_asset(MPC)
    assert m
    file=root/'Tools'/'art'/'T_Leap.png'
    task=setp(u.AssetImportTask(),filename=str(file),destination_path=BASE,automated=True,save=True,replace_existing=True)
    tools.import_asset_tasks([task])
    t=lib.load_asset(BASE+'/T_Leap')
    setp(t,srgb=True,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,never_stream=True)
    save(t)
    def slots(node):
        pins={key:node('CollectionParameter',-1160,760+165*i,collection=m,parameter_name=key) for i,key in enumerate(PARAMS)}
        pins['Notebook']=node('TextureObject',-1400,1750,texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        pins['Clock']=node('Time',-1100,1900)
        return pins
    body=finish.code.replace('return max(col,0.);',leap_hud.shader())
    assert finish.finish('M_LeapInk',slots,body)
    u.log('LEAP: hud ready')

def character():
    import leap_play
    stone_collection()
    assert tabby.installed(),'See README for the original local cat package.'
    if lib.does_asset_exist(PAWN):
        bp=lib.load_asset(PAWN)
    else:
        factory=setp(u.BlueprintFactory(),parent_class=u.Pawn)
        bp=tools.create_asset('BP_LeapCat',BASE,u.Blueprint,factory)
    B.compile_blueprint(bp)
    cdo=u.get_default_object(B.generated_class(bp))
    for typ,names in leap_play.FIELDS.items():
        for name in names.split():
            try:cdo.get_editor_property(name)
            except Exception:assert B.add_member_variable(bp,name,B.get_basic_type_by_name(typ)),name
    ss=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    handles=ss.k2_gather_subobject_data_for_blueprint(bp)
    named={str(F.get_variable_name(F.get_data(h))):h for h in handles}
    base=next(h for h in handles if F.is_root_component(F.get_data(h)))
    def component(name,cls,parent):
        if name not in named:
            args=u.AddNewSubobjectParams(parent_handle=parent,new_class=cls,blueprint_context=bp)
            handle,reason=ss.add_new_subobject(args)
            assert F.is_handle_valid(handle),str(reason)
            assert ss.rename_subobject(handle,name),name
            named[name]=handle
        return F.get_object_for_blueprint(F.get_data(named[name]),bp)
    component('Heading',u.SceneComponent,base)
    camera=component('MeadowCamera',u.CameraComponent,base)
    tabby.camera_defaults(camera)
    setp(camera,relative_rotation=u.Rotator(pitch=-35,yaw=0,roll=0),
         field_of_view=math.degrees(2*math.atan(660./1860.)),relative_location=u.Vector(-1523.62,71.3,1231.85))
    tabby.rig(bp,named,component)
    for i in 'AB':
        for part in ('Bumble','Buzz'):
            parent=base if part=='Bumble' else named['Bumble'+i]
            mesh=component(part+i,u.StaticMeshComponent,parent)
            mesh.set_static_mesh(lib.load_asset(BASE+'/SM_'+part))
            mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
            mesh.set_mobility(u.ComponentMobility.MOVABLE)
            loc=u.Vector(0,0,15) if part=='Buzz' else u.Vector(0,0,-2000)
            setp(mesh,relative_location=loc,generate_overlap_events=False)
    B.compile_blueprint(bp)
    graph=leap_play.graph(tabby.LAYERS)
    (root/'Saved'/'Leap.generated.dsl').write_text(graph,encoding='utf8')
    tool=u.get_default_object(u.BlueprintDslToolset)
    result=tool.call_method('Write',(bp.get_path_name(),graph,'EventGraph'))
    assert result and result.get_editor_property('revision')
    for warning in result.get_editor_property('warnings'):u.log_warning(str(warning)[:320])
    B.compile_blueprint(bp)
    cdo=u.get_default_object(B.generated_class(bp))
    setp(cdo,auto_possess_player=u.AutoReceiveInput.PLAYER0)
    save(bp)
    u.log('LEAP: pawn ready')

def level():
    from grade import afternoon
    stage=u.get_editor_subsystem(u.LevelEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    if lib.does_asset_exist(LEVEL):
        assert stage.load_level(LEVEL)
        for a in actors.get_all_level_actors():
            if a.actor_has_tag('LeapPractice'): assert actors.destroy_actor(a)
    else:assert stage.new_level(LEVEL,False)
    def spawn(cls,name,loc=(0,0,0),folder='Garden'):
        a=actors.spawn_actor_from_class(cls,u.Vector(*loc))
        assert a,name
        a.set_actor_label(name)
        a.set_folder_path(folder)
        setp(a,tags=['LeapPractice'])
        return a
    def mesh(path,loc=(0,0,0)):
        sm=lib.load_asset(path)
        assert sm,path
        name=sm.get_name()[3:]
        a=spawn(u.StaticMeshActor,name,loc,'Practice' if name.startswith('Rise') else 'Garden')
        c=a.static_mesh_component
        c.set_static_mesh(sm)
        if name.startswith('Rise'):c.set_material(0,lib.load_asset(BASE+'/M_LeapStone'))
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        if name.startswith(('Grass','SunSeeds','Reeds','Stream')):setp(c,cast_shadow=False)
        setp(c,bounds_scale=1.2)
    for path in lib.list_assets('/Game/Trail/Meshes'):
        name=path.rsplit('/',1)[-1].split('.')[0][3:]
        if name.startswith(('Earth','Meadow','Grass','Trees','RiverStones','Reeds','Stream','SunSeeds','WindHouse','Picnic','PaintProps','Pebbles')):
            mesh(path)
    for name in ['Belfry','Bridge','Posthouse','PostSign']:mesh('/Game/Meadow/Meshes/SM_'+name,(180,0,0) if name=='Belfry' else (0,0,0))
    for i,(y,_,_) in enumerate(LANES):mesh(BASE+'/SM_Rise'+str(i+1),(DEPTH,y,0))
    kitten=spawn(lib.load_blueprint_class(PAWN),'Clover',(DEPTH,LANES[0][0]+LANES[0][1],0),'Practice')
    setp(kitten,auto_possess_player=u.AutoReceiveInput.PLAYER0)
    spawn(u.PlayerStart,'Start',(DEPTH,LANES[0][0]+LANES[0][1],96))
    key=spawn(u.DirectionalLight,'Sun',(0,0,750))
    sky=spawn(u.DirectionalLight,'Bounce',(0,0,620))
    sky.set_actor_rotation(u.Rotator(pitch=-42,yaw=18,roll=0),False)
    post=spawn(u.PostProcessVolume,'Paper')
    ink=lib.load_asset('/Game/Meadow/Materials/M_LeapInk')
    assert ink
    afternoon(key,sky,post,ink)
    assert stage.save_current_level()
    u.log('LEAP: level ready')

if __name__=='__main__':
    cmd=u.SystemLibrary.get_command_line()
    steps={'-LeapArt':art,'-LeapStone':walls,'-LeapHUD':hud,'-LeapPawn':character,'-LeapMap':level}
    for fn in [v for k,v in steps.items() if k in cmd or (k=='-LeapStone' and '-LeapHUD' in cmd)] or steps.values():fn()
