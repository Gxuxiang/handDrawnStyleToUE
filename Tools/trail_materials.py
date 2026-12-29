import sys,unreal as u
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import palette as p,finish as f
from palette import lib,save,setp,base,tools
dest='/Game/Trail'
folder=dest+'/Materials'
path=folder+'/MPC_Chase'
if not lib.does_asset_exist(path):
    m=tools.create_asset('MPC_Chase',folder,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
    setp(m,vector_parameters=[setp(u.CollectionVectorParameter(),parameter_name=k,default_value=u.LinearColor(0,0,0,0)) for k in ['Progress','Guide']])
    save(m)
m=lib.load_asset(path)
def tex(name,ui=False):
    path=dest+'/Textures/'+name
    if not lib.does_asset_exist(path) or '-ArtUpdate' in u.SystemLibrary.get_command_line():
        task=setp(u.AssetImportTask(),filename=str(p.root/'Tools/art'/(name+'.png')),
                  destination_path=dest+'/Textures',automated=True,save=True,replace_existing=True)
        tools.import_asset_tasks([task])
    a=lib.load_asset(path)
    if ui:setp(a,srgb=True,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,never_stream=True)
    else:setp(a,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
    save(a)
    return a

def hud(node):
    return dict(Badges=node('TextureObject',-1100,840,texture=tex('T_TrailUI',True),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR),
             Progress=node('CollectionParameter',-1100,1040,collection=m,parameter_name='Progress'),
             Guide=node('CollectionParameter',-1100,1220,collection=m,parameter_name='Guide'),
             Clock=node('Time',-1100,1350))
def stamp(pos,src,sz):
    return """
    {
        float2 q=px-float2("""+pos+""");
        if(all(q>=0.) && all(q<float2("""+sz+"""))){
            float4 ui=Texture2DSampleLevel(Badges,BadgesSampler,(float2("""+src+""")+q)/1024.,0.);
            col=lerp(col,pow(abs(ui.rgb),1./2.2),ui.a);
        }
    }
"""
ui="""
if(Guide.z>.5){
    float2 px=v*float2(1600,900);
    float points=clamp(round(Progress.x),0.,6.);
    float secs=clamp(floor(Progress.y),0.,999.);
    float hint=round(Progress.z);
    if(points>=6.) col*=.6;
"""+stamp('32,29','0,points*87.','317,86')+stamp('1334,29','709,5','238,69')+"""
    [unroll] for(int digit=0;digit<3;digit++){
        float n=fmod(floor(secs/pow(10.,2.-digit)),10.);
"""+stamp('1420.+27.*digit,37','1.+n*33.,907.','32,48')+"""
    }
    if(points>=6.){
"""+stamp('541,321','0,630','523,262')+"""
    }else{
"""+stamp('535,807','329,370','532,72')+stamp('628,34','329,70.*hint','345,69')+"""
        if(hint==0. || hint==4.){
            float2 aim=normalize(float2(Guide.y,-Guide.x*.536)+.000001);
            float2 r=px-float2(800,454)-aim*(117.+5.*sin(5.*Clock));
            float2 ar=float2(dot(r,aim),dot(r,float2(-aim.y,aim.x)));
            float sd=max(abs(ar.x+abs(ar.y)*.82)-5.,abs(ar.y)-14.);
            col=lerp(col,float3(.102,.213,.216),1.-smoothstep(2.,3.,sd));
            col=lerp(col,float3(1.,.84,.34),1.-smoothstep(-1.,0.,sd));
        }
    }
}
return max(col,0.);
"""
if '-UIOnly' not in u.SystemLibrary.get_command_line():
    p.ground=p.ground.replace('/4096.','/10240.')
    r=tex('T_TrailRoots')
    for fam in ['Grass','Meadow']:
        p.make(fam,lib.load_asset(base+'/Textures/T_FieldNoise'),lib.load_asset(base+'/Textures/T_LeafStrokes'),r,dest)
    for asset in lib.list_assets(dest+'/Meshes'):
        sm=lib.load_asset(asset)
        g=sm.get_name()[3:]
        family='Enamel' if g.startswith(('Cat','Wing','Butterfly','Halo')) else p.kind(g)
        root=dest if family in ('Grass','Meadow') else base
        material=lib.load_asset(root+'/Materials/M_'+family)
        assert sm and material
        if sm.get_material(0)!=material:
            sm.set_material(0,material)
            save(sm)
mat=f.finish('M_TrailInk',hud,f.code.replace('return max(col,0.);',ui))
u.log('MEOW materials ready')
