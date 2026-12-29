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
params=list(m.get_editor_property('vector_parameters'))
if not any(str(c.get_editor_property('parameter_name'))=='Trajectory' for c in params):
    params.append(setp(u.CollectionVectorParameter(),parameter_name='Trajectory',default_value=u.LinearColor(0,0,0,0)))
    setp(m,vector_parameters=params)
    save(m)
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
             Arc=node('CollectionParameter',-1100,1390,collection=m,parameter_name='Trajectory'),
             Clock=node('Time',-1100,1540))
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
"""+stamp('300,803','0,951','1000,68')+stamp('628,34','hint<5.?329.:677.,hint<5.?70.*hint:80.+70.*(hint-5.)','345,69')+"""
        // Guide.z is 0 for portrait, 1 for play and 2..3 during wind-up.
        if(Guide.z>=2.){
            float charge=saturate(Guide.z-2.);
            float3 ink=float3(.085,.213,.216);
            float3 hue=lerp(float3(.48,.94,.82),float3(1.,.79,.29),charge);
            float2 bar=px-float2(800,766);
            float2 capsule=float2(max(abs(bar.x)-128.,0.),bar.y);
            float edge=length(capsule);
            col=lerp(col,ink,1.-smoothstep(13.,15.,edge));
            col=lerp(col,float3(.99,.88,.65),1.-smoothstep(.5,1.5,abs(edge-11.)));
            col=lerp(col,hue,(1.-smoothstep(7.,8.,edge))*step(bar.x,270.*charge-135.));
            float tick=abs(abs(bar.x)-45.);
            col=lerp(col,ink,step(tick,1.3)*step(abs(bar.y),7.));
            // Project the exact world curve used by hunt.solve. Arc = camera offset, rise, lift.
            float2 relative=px-float2(800.,499.3-.9128*Arc.x);
            float2 travel=float2(Guide.y,-Guide.x*.536)*1.08108;
            float2 aim=travel-float2(0.,.9128*Arc.y);
            float cursor=length((relative-aim)*float2(1.,1.86));
            float3 arcInk=hint==14.?float3(1.,.25,.19):hint==15.?float3(.38,1.,.79):float3(1.,.48,.29);
            if(abs(relative.x-aim.x*.5)<abs(aim.x)*.5+10.){
                float dist=99.;
                float count=clamp(round((length(aim)+Arc.z*1.25)/34.),7.,24.);
                [loop] for(int k=0;k<int(count);k++){
                    float2 u=(float(k)+float2(.18,.71))/count;
                    float2 h=.9128*(4.*Arc.z*u*(1.-u)+Arc.y*u*u);
                    float2 a=travel*u.x-float2(0.,h.x);
                    float2 b=travel*u.y-float2(0.,h.y);
                    float2 ab=b-a;
                    float2 q=relative-a;
                    dist=min(dist,length(q-ab*saturate(dot(q,ab)/max(.001,dot(ab,ab)))));
                }
                float fade=smoothstep(26.,60.,length(relative))*smoothstep(10.,24.,cursor);
                col=lerp(col,float3(.28,.125,.1),.78*fade*(1.-smoothstep(2.5,3.8,dist)));
                col=lerp(col,arcInk,fade*(1.-smoothstep(1.3,2.4,dist)));
            }
            col=lerp(col,ink,.88*(1.-smoothstep(10.,13.,cursor)));
            col=lerp(col,arcInk,1.-smoothstep(6.,8.,cursor));
        }
        if(hint==6.){
            [unroll] for(int k=0;k<4;++k){
                float angle=Clock*5.+1.5707963*k;
                float2 halo=px-float2(800.+50.*cos(angle),352.+12.*sin(angle));
                float star=pow(abs(halo.x),.60)+pow(abs(halo.y),.60);
                col=lerp(col,float3(1.,.84,.26),1.-smoothstep(3.8,4.8,star));
            }
        }
        if(Guide.z<2. && (hint==0. || hint==4. || hint==8. || hint==7. || hint>=11.)){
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
# Preserve small facial features around the tracked player at gameplay zoom.
track=f.code.replace('float2 center=uv+', """
float focus=1.-smoothstep(65.,147.,length((v-float2(.5,.505))*float2(1600.,900.)));
float2 center=uv+""").replace('size*Tooth;', 'size*Tooth*(1.-.76*focus);').replace('),Strength);', '),Strength*(1.-.63*focus));')
mat=f.finish('M_TrailInk',hud,track.replace('return max(col,0.);',ui))
u.log('MEOW materials ready')
