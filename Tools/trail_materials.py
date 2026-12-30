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
vectors=list(m.get_editor_property('vector_parameters'))
scalars=list(m.get_editor_property('scalar_parameters'))
for name in ['Trajectory','Album','Leaf','Chapter','Marks','Rewards','Instinct','Track','Sight']:
    if not any(str(c.get_editor_property('parameter_name'))==name for c in vectors):
        vectors.append(setp(u.CollectionVectorParameter(),parameter_name=name,default_value=u.LinearColor(0,0,0,0)))
for name,value in [('StampTime',1.),('NewEntry',0.)]:
    if not any(str(c.get_editor_property('parameter_name'))==name for c in scalars):
        scalars.append(setp(u.CollectionScalarParameter(),parameter_name=name,default_value=value))
if len(vectors)!=len(m.get_editor_property('vector_parameters')) or len(scalars)!=len(m.get_editor_property('scalar_parameters')):
    setp(m,vector_parameters=vectors,scalar_parameters=scalars)
    save(m)

def tex(name,ui=False,source='art'):
    path=dest+'/Textures/'+name
    cmd=u.SystemLibrary.get_command_line()
    chapter_only='-ChapterArtOnly' in cmd
    exists=lib.does_asset_exist(path)
    if chapter_only and name!='T_ChapterUI' and exists:
        return lib.load_asset(path)
    if not exists or '-ArtUpdate' in cmd or (chapter_only and name=='T_ChapterUI'):
        task=setp(u.AssetImportTask(),filename=str(p.root/'Tools'/source/(name+'.png')),
                  destination_path=dest+'/Textures',automated=True,save=True,replace_existing=True)
        tools.import_asset_tasks([task])
    a=lib.load_asset(path)
    if ui:setp(a,srgb=True,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,never_stream=True)
    else:setp(a,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
    save(a)
    return a

def hud(node):
    return dict(**album_hud.inputs(node,tex,m,u), **chapter_hud.inputs(node,tex,m,u),
             Sight=node('CollectionParameter',-1400,2450,collection=m,parameter_name='Sight'),
             Badges=node('TextureObject',-1100,840,texture=tex('T_TrailUI',True),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR),
             Progress=node('CollectionParameter',-1100,1040,collection=m,parameter_name='Progress'),
             Guide=node('CollectionParameter',-1100,1220,collection=m,parameter_name='Guide'),
             Arc=node('CollectionParameter',-1100,1390,collection=m,parameter_name='Trajectory'),
             Clock=node('Time',-1100,1540),
             StampTime=node('CollectionParameter',-1100,1720,collection=m,parameter_name='StampTime'),
             FlutterSheet=node('TextureObject',-1100,1910,texture=tex('T_JournalFlutter',True,'rive'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR),
             StampSheet=node('TextureObject',-1100,2150,texture=tex('T_JournalStamp',True,'rive'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR))
def stamp(pos,src,sz):
    return """
    {
        float2 q=px-float2("""+pos+""");
        if(all(q>=0.) && all(q<float2("""+sz+"""))){
            float4 ui=Texture2DSampleLevel(Badges,BadgesSampler,(float2("""+src+""")+max(q,.25))/1024.,0.);
            col=lerp(col,pow(abs(ui.rgb),1./2.2),ui.a);
        }
    }
"""
def rive_sheet(name,center,diameter,frame):
    # Transparent 8×8 frame sheets sampled from the two Rive timelines.
    return """
    {
        float2 uvRive=(px-float2("""+center+"""))/("""+str(diameter)+""") + .5;
        if(all(uvRive>=0.) && all(uvRive<1.)){
            float picture="""+frame+""";
            float2 cell=float2(fmod(picture,8.),floor(picture/8.));
            float2 sheetUV=(cell+clamp(uvRive,.004,.996))*.125;
            float4 art=Texture2DSampleLevel("""+name+""","""+name+"""Sampler,sheetUV,0.);
            col=lerp(col,pow(abs(art.rgb),1./2.2),art.a);
        }
    }
"""

ui="""
if(Guide.z>.5 && Album.x<=.001 && Chapter.x<.5){
    bool classic=Chapter.y<.5;
    // Use UE's live view for target, paws and each point on the world arc.
    // Positions are in cm near the meadow origin, UI in 1600 x 900 pixels.
    struct FTrailProjection {
        float2 screen(float4 clipPos){
            return float2(800.,450.)+float2(800.,-450.)*clipPos.xy/max(1.,clipPos.w);
        }
    };
    FTrailProjection lens;
    float2 px=v*float2(1600,900);
    float3 offsetWS=DFDemote(PrimaryView.PreViewTranslation);
    float3 pawWS=float3(Progress.w,Guide.w,Arc.x)+offsetWS;
    float4 pawClip=mul(float4(pawWS,1.),PrimaryView.TranslatedWorldToClip);
    float2 pawPx=lens.screen(pawClip);
    float4 travelClip=mul(float4(Guide.xy,0.,0.),PrimaryView.TranslatedWorldToClip);
    float2 butterflyPx=lens.screen(mul(float4(Sight.xyz+offsetWS,1.),PrimaryView.TranslatedWorldToClip));
    float2 toWing=px-butterflyPx;
    float wingDist=length(toWing);
    // Arc.w comes from the same range checks that govern the paw and leap.
    bool catchReady=Arc.w>.5 && Sight.w<.5;
    if(Instinct.y>.5 && Sight.w<.5 && Chapter.y>.5){
        float2 d=v-.5;
        float l=dot(col,float3(.26,.62,.12));
        float clear=1.-smoothstep(50.,118.,wingDist);
        float3 shade=lerp(col,l*float3(.88,1.,1.08),.47)*(1.-smoothstep(.08,.47,dot(d,d))*.33);
        col=lerp(shade,col*1.12,clear);
        if(!catchReady && wingDist>54. && wingDist<69.){
            float angleQ=atan2(toWing.y,toWing.x);
            float dash=smoothstep(.05,.65,cos(14.*angleQ-Clock*1.5));
            float edge=abs(wingDist-61.-2.*sin(3.*angleQ+Clock*2.)-1.3*cos(5.*angleQ));
            col=lerp(col,float3(.68,1.,.92),(.36+.63*dash)*(1.-smoothstep(.8,2.6,edge)));
        }
    }
    // A warm brushstroke, two broken highlights and small four-point glints.
    // Leave the centre transparent so the wing pattern stays legible.
    if(catchReady && wingDist>29. && wingDist<69.){
        float theta=atan2(toWing.y,toWing.x);
        float breath=sin(Clock*4.6);
        float rim=45.+1.6*breath+1.0*sin(3.*theta+.4)+.7*cos(5.*theta);
        float band=abs(wingDist-rim);
        float nib=1.65+.46*cos(2.*theta+.7)+.32*sin(7.*theta);
        float glint=.5+.5*cos(2.*theta+Clock*1.7);
        float3 gilt=lerp(float3(1.,.67,.08),float3(1.,.96,.56),glint);
        col+=float3(1.,.61,.05)*(.27+.05*breath)*exp2(-.022*band*band);
        col=lerp(col,float3(.45,.21,.034),.78*(1.-smoothstep(nib+.2,nib+2.1,band)));
        col=lerp(col,gilt,1.-smoothstep(nib-.65,nib+.65,band));
        float streak=abs(wingDist-rim-5.-sin(4.*theta));
        col=lerp(col,float3(1.,.92,.45),smoothstep(.6,.95,glint)*(1.-smoothstep(.35,1.55,streak)));
        [unroll] for(int s=0;s<3;s++){
            float starPhase=Clock*3.5+float(s)*2.1;
            float azimuth=-.85+float(s)*2.28+.065*sin(starPhase);
            float2 pStar=abs(toWing-float2(cos(azimuth),sin(azimuth))*(51.+2.*cos(starPhase)));
            float ray=sqrt(pStar.x*1.25)+sqrt(pStar.y);
            col=lerp(col,float3(1.,.74,.10),1.-smoothstep(2.7,3.5,ray));
            col=lerp(col,float3(1.,1.,.84),1.-smoothstep(1.9,2.65,ray-.32*sin(starPhase)));
        }
    }
    float points=clamp(round(Progress.x),0.,6.);
    float secs=clamp(floor(Progress.y),0.,999.);
    float hint=clamp(round(Progress.z),0.,21.);
    bool victory=classic && points>=6.;
    if(classic){
    if(victory){
        col*=float3(.54,.48,.43);
"""+stamp('622,219','666,120','356,462')+"""
    }else{
"""+stamp('19,11','0,0','360,118')+stamp('1334,14','365,0','246,98')+"""
"""+stamp('252,31','620.+30.*points,0','30,42')+"""
        if(px.x>=117. && px.x<117.+36.*points){
            float wingIndex=floor((px.x-117.)/36.);
"""+stamp('117.+36.*wingIndex,73','630.+36.*wingIndex,60','36,32')+"""
        }
    }
    if(victory){
"""+rive_sheet('FlutterSheet','800,349',116,'floor(frac(Clock*.5)*64.)')+"""
    }else{
"""+rive_sheet('FlutterSheet','84,75',74,'floor(frac(Clock*.5)*64.)')+"""
    }
    if(points>.5){
"""+rive_sheet('StampSheet','victory?896.:267.,victory?293.:52.','victory?78.:56.','floor(saturate(StampTime)*63.)')+"""
    }
    [unroll] for(int digit=0;digit<3;digit++){
        float n=fmod(floor(secs/pow(10.,2.-digit)),10.);
"""+stamp('(victory?772.:1446.)+22.*digit,victory?508.:39.','620.+n*30.,0','30,42')+"""
    }
    // JOURNAL_BADGE
    }
    if(!classic){
"""+stamp('1334,14','365,0','246,98')+"""
        [unroll] for(int digit=0;digit<3;digit++){
            float n=fmod(floor(secs/pow(10.,2.-digit)),10.);
"""+stamp('1446.+22.*digit,39.','620.+n*30.,0','30,42')+"""
        }
    }
    if(!victory){
        if(classic){
"""+stamp('220,807','0,940','1024,84')+"""
        }
        if(classic || (Chapter.y==4. && hint>=11.) || hint==6. || hint==14. || hint==21.){
"""+stamp('635,19','330.*floor(hint/11.),120.+74.*fmod(hint,11.)','330,74')+"""
        }
        // Guide.z is 0 for portrait, 1 for play and 2..3 during wind-up.
        if(Guide.z>=2.){
            float charge=saturate(Guide.z-2.);
            float3 ink=float3(.23,.18,.11);
            float thumb=705.+238.*charge;
"""+stamp('623,747','666,px.x<=thumb?668.:600.','354,64')+stamp('thumb-16.,761','666,738','32,32')+"""
            // Apply perspective division after evaluating the 3D trajectory.
            float2 relative=px-pawPx;
            float4 verticalClip=PrimaryView.TranslatedWorldToClip[2];
            float2 aim=lens.screen(pawClip+travelClip+verticalClip*Arc.y)-pawPx;
            float cursor=length((relative-aim)*float2(1.,1.86));
            float arcAlpha=catchReady?lerp(.18,1.,smoothstep(44.,56.,wingDist)):1.;
            float3 arcInk=(hint==14. || hint==21.)?float3(1.,.25,.19):hint==15.?float3(.38,1.,.79):float3(1.,.62,.29);
            // Positive camera depth keeps the projected arc inside its control triangle.
            float ctrlX=lens.screen(pawClip+travelClip*.5+verticalClip*(2.*Arc.z)).x-pawPx.x;
            if(relative.x>=min(0.,min(ctrlX,aim.x))-4. && relative.x<=max(0.,max(ctrlX,aim.x))+4.){
                float dist=99.;
                float count=clamp(round((length(aim)+Arc.z*1.25)/34.),7.,24.);
                [loop] for(int k=0;k<int(count);k++){
                    float2 u=(float(k)+float2(.18,.71))/count;
                    float2 h=4.*Arc.z*u*(1.-u)+Arc.y*u*u;
                    float2 a=lens.screen(pawClip+travelClip*u.x+verticalClip*h.x)-pawPx;
                    float2 b=lens.screen(pawClip+travelClip*u.y+verticalClip*h.y)-pawPx;
                    float2 ab=b-a;
                    float2 q=relative-a;
                    dist=min(dist,length(q-ab*saturate(dot(q,ab)/max(.001,dot(ab,ab)))));
                }
                float fade=arcAlpha*smoothstep(26.,60.,length(relative))*smoothstep(10.,24.,cursor);
                col=lerp(col,float3(.28,.125,.1),.78*fade*(1.-smoothstep(2.5,3.8,dist)));
                col=lerp(col,arcInk,fade*(1.-smoothstep(1.3,2.4,dist)));
            }
            col=lerp(col,ink,.88*arcAlpha*(1.-smoothstep(10.,13.,cursor)));
            col=lerp(col,arcInk,arcAlpha*(1.-smoothstep(6.,8.,cursor)));
        }
        if(hint==6.){
            [unroll] for(int k=0;k<4;++k){
                float angle=Clock*5.+1.5707963*k;
                float2 halo=px-pawPx-float2(50.*cos(angle),-147.+12.*sin(angle));
                float star=pow(abs(halo.x),.60)+pow(abs(halo.y),.60);
                col=lerp(col,float3(1.,.84,.26),1.-smoothstep(3.8,4.8,star));
            }
        }
        if(!catchReady && Guide.z<2. && (hint==0. || hint==4. || hint==8. || hint==7. ||
           (hint>=11. && hint<=13.) || (hint>=16. && hint<=20.))){
            float2 aim=normalize(lens.screen(pawClip+travelClip)-pawPx+.000001);
            float2 r=px-pawPx+float2(0.,45.)-aim*(117.+5.*sin(5.*Clock));
            float2 ar=float2(dot(r,aim),dot(r,float2(-aim.y,aim.x)))+float2(30,25);
            if(all(ar>=0.) && all(ar<float2(60,50))){
                float4 paperArrow=Texture2DSampleLevel(Badges,BadgesSampler,(float2(720,744)+ar)/1024.,0.);
                col=lerp(col,pow(abs(paperArrow.rgb),1./2.2),paperArrow.a);
            }
        }
    }
}
return max(col,0.);
"""
if '-UIOnly' not in u.SystemLibrary.get_command_line() and '-AlbumParamsOnly' not in u.SystemLibrary.get_command_line():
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
if '-AlbumParamsOnly' not in u.SystemLibrary.get_command_line():
    import album_hud,chapter_hud
    ui=album_hud.spread()+ui.replace('// JOURNAL_BADGE',album_hud.gameplay())
    ui=ui.replace('return max(col,0.);','if(Chapter.y>.5 && Album.x<=.001){'+chapter_hud.render()+'}\nreturn max(col,0.);')
    mat=f.finish('M_TrailInk',hud,track.replace('return max(col,0.);',ui))
u.log('MEOW materials ready')
