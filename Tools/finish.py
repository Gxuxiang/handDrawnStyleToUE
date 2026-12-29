"""Light scattering and brush finishing for the orthographic scene."""
import unreal as u
from palette import setp, save, base, edit, lib, tools

code = """
float2 v=GetViewportUV(Parameters);
float2 texel=GetSceneTextureBufferSize(14).zw;
float2 uv=GetDefaultSceneTextureUV(Parameters,14);
float size=View.ViewSizeAndInvSize.x/1600.;
float2 xy=v*float2(1600.,1600.*View.ViewSizeAndInvSize.y*View.ViewSizeAndInvSize.z);
// Anchor surface variation to camera translation for the fixed ortho lens.
xy+=.86486*float2(Camera.y,-.536*Camera.x-.844*Camera.z);
float2 tilt=float2(xy.x+.34*xy.y,xy.y);
float a=Texture2DSample(Field,FieldSampler,tilt/18.).r-.5;
float b=Texture2DSample(Field,FieldSampler,tilt.yx/24.+.25).r-.5;
float c=Texture2DSample(Field,FieldSampler,xy/7.1).r-.5;
float2 center=uv+(float2(a,b)+float2(c,-c)*.68)*texel*size*Tooth;
float3 src=SceneTextureLookup(ClampSceneTextureUV(center,14),14,true).rgb;
float3 total=0;
float weight=0;
// Prefer the least variable of four neighbouring washes; keep thin ink lines.
[unroll] for(int sector=0;sector<4;sector++){
    float2 dir=float2((sector&1)?1.:-1.,(sector&2)?1.:-1.);
    float2 d=dir*texel*size;
    float2 dx=float2(d.x*1.85,-d.x*.43);
    float2 dy=float2(d.y*.41,d.y*1.41);
    float3 x=SceneTextureLookup(ClampSceneTextureUV(center+dx,14),14,true).rgb;
    float3 y=SceneTextureLookup(ClampSceneTextureUV(center+dy,14),14,true).rgb;
    float3 z=SceneTextureLookup(ClampSceneTextureUV(center+dx+dy,14),14,true).rgb;
    float3 avg=(x+y+z+src)*.25;
    float3 delta=(x*x+y*y+z*z+src*src)*.25-avg*avg;
    float w=1./(1.+dot(abs(delta),float3(84.,128.,65.)));
    total+=avg*w*w;
    weight+=w*w;
}
float3 col=lerp(Scene.rgb,lerp(src,total/max(.00001,weight),.71),Strength);
float up=pow(1.-saturate(v.y),2.75);
float sun=exp(-6.4*pow(abs(v.x-.55+.18*v.y),2.));
float halo=up*(.37+.7*sun);
float shafts=.5+.5*sin(33.*(v.x+v.y*.49)+.4);
float air=(.022+Mist*(halo+.105*up*shafts))*(1.-.86*Night);
col=lerp(col,float3(1.05,.753,.442),air);
col+=float3(.013,.013,.021)*(1.-col)+(.01*c+.007*a);
return max(col,0.);
"""

def enum(cls,part):
    for name in dir(cls):
        if name.lower().replace('_','').endswith(part.replace('_','')):return getattr(cls,name)
    raise RuntimeError(str(dir(cls)))

def finish(name="M_Gouache",extension=None,body=code):
    folder=base+'/Materials'
    path=folder+'/'+name
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:
        mat=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    setp(mat,material_domain=u.MaterialDomain.MD_POST_PROCESS,
         blendable_location=enum(u.BlendableLocation,"scene_color_after_tonemapping"))
    def node(kind,x,y,**kw):
        return setp(edit.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**kw)
    ins=dict(Camera=node('CameraPositionWS',-1040,-625),
             Scene=node('SceneTexture',-1040,-450,scene_texture_id=enum(u.SceneTextureId,"post_process_input0")),
             Night=node('CollectionParameter',-1040,-205,collection=lib.load_asset(folder+'/MPC_Valley'),parameter_name='Night'),
             Field=node('TextureObject',-1040,-20,texture=lib.load_asset(base+'/Textures/T_FieldNoise'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS))
    for i,(key,val) in enumerate([('Tooth',1.95),('Strength',.62),('Mist',.327)]):
        ins[key]=node('ScalarParameter',-1040,165+i*141,parameter_name=key,default_value=val)
    if extension:ins.update(extension(node))
    shader=node('Custom',-540,-230,description='Broken edges and golden light',code=body,
                inputs=[setp(u.CustomInput(),input_name=k) for k in ins],output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    for k,src in ins.items():assert edit.connect_material_expressions(src,'',shader,k)
    assert edit.connect_material_property(shader,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    errors=edit.recompile_material(mat)
    if errors:raise RuntimeError(str(errors))
    save(mat)
    return mat
