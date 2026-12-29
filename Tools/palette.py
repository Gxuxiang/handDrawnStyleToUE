"""Bramblebrook hand-painted materials, generated as editable UE graphs."""
import unreal as u
import pathlib
root=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
base='/Game/Meadow'
lib=u.EditorAssetLibrary
edit=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def save(asset):
    assert lib.save_loaded_asset(asset,False),asset.get_path_name()
def setp(ob,**kv):
    for key,val in kv.items(): ob.set_editor_property(key,val)
    return ob
def texture(name,folder='MeadowStudy'):
    path=base+'/Textures/'+name
    if not lib.does_asset_exist(path) or (name=='T_Planting' and '-RefreshPlanting' in u.SystemLibrary.get_command_line()):
        task=setp(u.AssetImportTask(),filename=str(root/folder/(name+'.png')),
                  destination_path=base+'/Textures',automated=True,save=True,replace_existing=True)
        tools.import_asset_tasks([task])
    tex=lib.load_asset(path)
    setp(tex,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
    save(tex)
    return tex

def architectural_atlas():
    path=base+'/Textures/T_Atelier'
    if not lib.does_asset_exist(path):
        task=setp(u.AssetImportTask(),filename=str(root/'Tools/art/T_Atelier.png'),
                  destination_path=base+'/Textures',automated=True,save=True)
        tools.import_asset_tasks([task])
    tex=lib.load_asset(path)
    assert tex
    setp(tex,srgb=True,compression_settings=u.TextureCompressionSettings.TC_DEFAULT)
    mode=type(tex.get_editor_property('power_of_two_mode'))
    option=next(k for k in dir(mode) if k.lower().replace('_','')=='stretchtopoweroftwo')
    setp(tex,power_of_two_mode=getattr(mode,option))
    save(tex)
    u.log('ATELIER RGB '+tex.get_path_name()+' '+str(tex.get_editor_property('power_of_two_mode')))
    return tex

# Surface inputs are ordinary texture objects and scalar parameters.
def wind_parameters():
    folder=base+'/Materials'
    if lib.does_asset_exist(folder+'/MPC_Breeze'):return lib.load_asset(folder+'/MPC_Breeze')
    asset=tools.create_asset('MPC_Breeze',folder,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
    knobs=[('WindStrength',1.),('SpeedCM',345.),('GustSpacingCM',1730.),('CrossSlope',.34)]
    setp(asset,scalar_parameters=[setp(u.CollectionScalarParameter(),parameter_name=k,default_value=v) for k,v in knobs])
    save(asset)
    return asset

wave="""
float2 xy=Pos.xy;
float t=Seconds-Lag;
float air=saturate(Strength*.5)*2.;
// A single band moves diagonally across the water and through the valley.
// Front curvature, strength and spacing vary with the upwind distance.
float bend=xy.y+Slope*xy.x+46.*sin(.0071*xy.x+.9)+25.*sin(.015*xy.x+.0029*xy.y);
float travel=t*max(0.,Speed);
float s=(bend-travel-143.)/max(370.,Spacing);
float phase=6.2831853*(s+.078*sin(s*2.66)+.036*sin(xy.x*.012+travel*.002));
float power=.795+.175*sin(.0019*travel+.002*xy.y)+.09*cos(.009*xy.x-.0012*travel);
float crest=pow(saturate(.5+.5*cos(phase)),6.)*power;
float front=pow(saturate(.5+.5*cos(phase-.98)),10.)*power;
float tail=pow(saturate(.5+.5*cos(phase+1.38)),11.)*power;
float gleam=(crest*.295-front*.277-tail*.083)*air;
"""
ground="""
// Watercolour washes span both the soil and the roots. Coordinates do
// not move with wind. A second scale of dabs breaks up the band edges.
float2 uv=Pos.xy/1030.;
float n=Texture2DSample(Field,FieldSampler,uv).r;
float patch=Texture2DSample(Field,FieldSampler,Pos.xy/319.).r;
float2 paper=float2(Pos.y-.16*Pos.x,-.67*Pos.x);
float dry=Texture2DSample(Field,FieldSampler,paper/86.).r-.5;
float ink=Texture2DSample(Brush,BrushSampler,paper/260.).r*2.-1.;
float stain=Texture2DSample(Roots,RootsSampler,Pos.yx/4096.+.5).r;
float d=abs(Pos.y);
float y0=sign(Pos.y)*50.*sin(max(0.,d-215.)/175.);
float roadDist=abs(Pos.x-y0);
float houseDist=abs(Pos.y-464.+20.*sin(.024*Pos.x))+max(0.,abs(Pos.x-119.)-95.);
float bellDist=abs(Pos.y+425.)+max(0.,abs(Pos.x-123.)-102.);
float dist=min(roadDist,min(houseDist+10.,bellDist+24.))+(n-.5)*74.+(patch-.5)*45.+dry*12.+ink*9.;
float lane=1.-smoothstep(16.,123.,dist);
float glade=Texture2DSample(Field,FieldSampler,float2((Pos.y-Pos.x*.69)/695.,Pos.x/375.)).r;
float veil=smoothstep(.42,.515,glade+ink*.1+dry*.18);
float touch=saturate(stain*1.26);
float broken=smoothstep(.27,.54,patch+.17*ink+.19*dry);
// The leading band is cool, a length of warm bristles trails it.
// Keep it anchored to the same propagation phase as the bent tips.
float2 combUV=float2(Pos.y*.91-Pos.x*.57,-Pos.x*.94-Pos.y*.34);
float rake=Texture2DSample(Field,FieldSampler,combUV/float2(163.,45.)).r-.5;
float tooth=Texture2DSample(Brush,BrushSampler,combUV/353.).r-.5;
float curl=phase+.235*sin(xy.x*.017+.004*travel)+.19*(patch-.5)+.114*rake+.091*tooth;
float brow=pow(saturate(.5+.5*cos(curl-.774)),29.);
float sweep=pow(saturate(.5+.5*cos(curl+.015)),10.);
float lip=pow(saturate(.5+.5*cos(curl-.28)),46.);
float bristles=smoothstep(.07,.235,tooth*.62+rake*.8+.17*dry);
float influence=WaveContrast*air*power*(1.-.38*lane)*(1.-.23*touch);
float warm=saturate(influence*(.435*sweep+.24*lip)*(.75+.22*broken+.53*bristles));
float coolEdge=saturate(influence*brow*(.336+.11*broken+.145*bristles));

float v=.106+.422*n+.198*patch+.13*dry+.149*ink+.246*lane-.235*touch;
v+=gleam*(.07+.27*broken)*(1.-.64*lane)+.10*warm-.09*coolEdge;
float3 cool=float3(.092,.133,.114);
float3 sage=float3(.163,.228,.071);
float3 grass=lerp(cool,sage,smoothstep(.06,.375,v));
grass=lerp(grass,float3(.334,.374,.071),.52*smoothstep(.367,.425,v)+.48*smoothstep(.32,.63,v));
grass=lerp(grass,float3(.633,.458,.093),.72*smoothstep(.525,.70,v)+.28*smoothstep(.611,.64,v));
float3 albedo=lerp(grass,float3(.722,.494,.194),lane*.135);
float shore=abs(Pos.y-(32.*sin(Pos.x/203.)+.00012*Pos.x*abs(Pos.x)))-(156.+10.*sin(Pos.x/103.)+14.*pow(abs(sin(Pos.x/180.)),2));
albedo*=.83+.17*smoothstep(0.,65.,shore);
albedo*=.888+.171*veil+.125*ink+.068*dry+gleam*(.46+.38*broken)*(1.-lane*.59);
albedo=lerp(albedo,albedo*float3(.19,.34,.55)+float3(.018,.023,.036),coolEdge);
albedo=lerp(albedo,albedo*float3(1.24,1.21,1.01)+float3(.318,.228,.067),warm);
albedo+=float3(.115,.085,.019)*bristles*warm;
"""
blades="""
float3 col=pow(saturate(Pigment.rgb),2.16);
float stem=smoothstep(1.,15.,Pos.z);
float value=saturate(.382+1.55*(Pigment.g-.51)+.29*(patch-.5)+.092*ink+.34*gleam);
float zone=smoothstep(.22,.68,v+.10*ink+gleam*.22);
float rim=smoothstep(.65,.93,value)*smoothstep(16.,37.,Pos.z);
float3 tip=lerp(float3(.064,.119,.085),float3(.485,.49,.097),smoothstep(.22,.81,value));
tip=lerp(tip,float3(.964,.775,.156),rim);
tip*=max(.2,1.+.17*ink+.15*dry+.48*gleam+.48*warm-.57*coolEdge);
tip+=float3(.32,.244,.065)*warm*(.5+rim);
tip=lerp(tip,albedo*float3(.79,.95,.88),.19+.28*(1.-zone));
float3 leaf=lerp(albedo,tip,stem*(.66+.19*value));
leaf*=1.-.146*stem*(1.-value);
float flower=step(Pigment.g*.987,Pigment.r);
if (Pos.y< -318. && Pos.x>453. && Pos.y> -690.)
    col=lerp(albedo,col*float3(1.79,1.16,.69),smoothstep(0.,42.,Pos.z));
return lerp(leaf,col*(1.12+gleam),max(flower,1.-smoothstep(-3.,4.,shore)));
"""
leaves="""
// This projection follows the illustration plane. Across lobe crossings
// the brush pattern and the palette remain continuous.
float2 p=float2(Pos.y,-.536*Pos.x-.844*Pos.z);
float n=Texture2DSample(Field,FieldSampler,p/186.).r-.5;
float scuff=Texture2DSample(Field,FieldSampler,p/55.).r-.5;
float dry=Texture2DSample(Field,FieldSampler,p/19.).r-.5;
float stroke=Texture2DSample(Brush,BrushSampler,p/253.).r-.5;
float fleck=Texture2DSample(Brush,BrushSampler,p/138.+.28).r-.5;
float brushwork=(.216*n+.165*scuff+.072*dry+.245*stroke+.12*fleck)*Detail;
float v=saturate(.963*Pigment.r-.021+brushwork+(.25+.22*stroke)*gleam);
float pine=1.-smoothstep(.051,.104,abs(Pigment.g-.55));
float bush=smoothstep(.68,.74,Pigment.g);
float3 blue=float3(.082,.159,.194);
float3 teal=float3(.103,.244,.134);
float3 leaf=float3(.192,.369,.056);
float3 lime=float3(.405,.557,.043);
float3 sun=float3(1.135,.814,.060);
float3 colour=lerp(blue,teal,smoothstep(.16,.32,v));
colour=lerp(colour,leaf,.65*smoothstep(.32,.382,v)+.35*smoothstep(.21,.49,v));
colour=lerp(colour,lime,.6*smoothstep(.545,.61,v)+.40*smoothstep(.39,.735,v));
colour=lerp(colour,sun,.48*smoothstep(.768,.825,v)+.52*smoothstep(.68,1.,v));
colour*=1.+.24*stroke+.124*dry+.14*scuff+.24*n+.045*pine;
colour*=1.-.085*bush;
colour+=float3(.22,.115,.015)*smoothstep(.57,.9,v)*pine;
colour*=.93+.07*pine+.08*smoothstep(.74,.88,v);
colour+=float3(.019,.012,.009)*(1.-v);
colour*=1.-.275*bush*(1.-smoothstep(-4.,34.,Pos.z));
float3 bark=pow(saturate(Pigment.rgb),2.16)*float3(.78,.92,1.04);
bark*=.91+.32*n+.138*scuff+.51*smoothstep(.67,.92,Pigment.r);
bark=lerp(float3(.107,.13,.072),bark,smoothstep(-3.,24.,Pos.z+12.*stroke));
return lerp(bark,colour*(1.+.55*gleam),smoothstep(.003,.032,Weight));
"""
edge="""
float2 p=float2(Pos.y,-.536*Pos.x-.844*Pos.z);
float n=Texture2DSample(Field,FieldSampler,p/33.).r-.5;
float m=Texture2DSample(Field,FieldSampler,p/12.).r-.5;
float stroke=Texture2DSample(Brush,BrushSampler,p/230.).r-.5;
float coverage=.65-dot(Card,Card)+.79*n+.51*m+1.84*stroke;
return max(1.-step(.01,length(Card)),step(0.,coverage));
"""
stream="""
float x=Pos.y, y=Pos.x;
float center=32.*sin(y/203.)+.00012*y*abs(y);
float width=156.+10.*sin(y/103.)+14.*pow(abs(sin(y/180.)),2);
float bank=width-abs(x-center);
float a=Texture2DSample(Field,FieldSampler,float2(x*.0043,(y+Seconds*44.)*.0021)).r;
float drift=x-center*.64+17.*a+4.*sin(.02*y+Seconds*1.7);
float b=Texture2DSample(Field,FieldSampler,float2(drift*.0087+y*.00057,(y+Seconds*90.)*.0032)).r;
float rim=smoothstep(0.,110.,bank+15.*(a-.5));
float3 base=lerp(float3(.184,.294,.31),float3(.091,.146,.191),rim);
float riffle=smoothstep(.42,.78,a*.74+b*.55);
base*=.63+.54*a+.25*b+gleam*(.36+riffle*.66);
base+=float3(.045,.073,.087)*crest*air*riffle*(.37+a*a);
float ripples=Texture2DSample(Field,FieldSampler,float2(drift*.025,(y+Seconds*102.)*.0044+a*.13)).r;
float lines=pow(saturate(.80*ripples+.20*b),4.)*.21;
float foam=1.-smoothstep(3.,9.,abs(bank-21.-sin(y*.065+Seconds*3.)*5.)+a*5.);
float sparkle=Texture2DSample(Field,FieldSampler,float2(drift*.0087+y*.00095+a*.25,(y+Seconds*28.+b*12.+ripples*4.)*.033)).r;
float2 st=float2(drift/32.,(y+Seconds*44.)/27.);
float2 cell=floor(st);
float2 random=frac(sin(float2(dot(cell,float2(22.318,49.143)),dot(cell,float2(28.319,21.317))))*9476.8);
float2 drop=frac(st)-.5-(random-.5)*.46;
drop.y+=drop.x*(.12*sin(Seconds+cell.x)+.04);
float pulse=pow(saturate(.5+.5*cos(Seconds*3.+random.y*21.)),4.);
float glint=(1.-smoothstep(.3,1.,length(drop*float2(4.,10.))))*pulse;
float light=smoothstep(.72,.88,sparkle)*smoothstep(.3,.78,a);
return base+float3(.65,.89,1.)*(lines*.40+foam*.26+light*.235)+float3(1.,.97,.81)*glint*1.85;
"""
object_color="""
float3 c=pow(saturate(Pigment.rgb),2.16);
float2 uv=float2(Pos.y+.21*Pos.x,-Pos.z-.49*Pos.x);
float coarse=Texture2DSample(Field,FieldSampler,uv/174.).r-.5;
float fleck=Texture2DSample(Brush,BrushSampler,uv/184.).r-.502;
float dab=Texture2DSample(Field,FieldSampler,uv/44.).r-.5;
float dry=Texture2DSample(Field,FieldSampler,uv/13.).r-.5;
float patch=smoothstep(.04,.085,coarse+dab*.29+fleck*.32)-.4;
float wash=coarse*.29+fleck*.21+dab*.13+dry*.09+patch*.126;
float3 paint=lerp(c,c*float3(.81,.83,.83)+float3(.023,.018,.029),saturate(Detail));
// Drag the dry brush along the tile slope, plaster or timber grain.
float2 grainUV=float2(uv.x,uv.y-.54*abs(Pos.y-465.));
float bristle=Texture2DSample(Field,FieldSampler,grainUV/float2(93.,16.)).r-.5;
float scratch=Texture2DSample(Field,FieldSampler,float2(Pos.z+Pos.x,Pos.y)/float2(121.,13.)).r-.5;
float wood=smoothstep(.04,.14,Pigment.r-Pigment.g)*(1.-smoothstep(.49,.75,Pigment.g));
float clay=wood*smoothstep(182.,215.,Pos.z)*smoothstep(.52,.8,Pigment.r);
float ivy=smoothstep(.01,.095,Pigment.g-Pigment.r)*smoothstep(.064,.196,Pigment.g-Pigment.b);
float glaze=smoothstep(.05,.26,Pigment.g-Pigment.r)*(1.-ivy);
float pigment=lerp(scratch,bristle,clay);
float scumble=smoothstep(.014,.08,dab*.63+coarse+.35*fleck+.245*pigment);
float wipe=smoothstep(.174,.246,pigment+coarse*.39+.44*fleck);
float3 copper=float3(.079,.044,.014)*wipe*wood*(.34+.63*clay);
float3 violet=float3(.015,.011,.035)*(1.-scumble);
paint=lerp(paint,paint*float3(.885,.97,1.06)+float3(.031,.017,.032),wood*Detail);
paint+=Detail*(copper+violet);
paint*=1.+Detail*(.76*wash+.106*(scumble-.45)+wood*(.165*pigment+.042*wipe));
float3 herbs=lerp(float3(.074,.14,.077),float3(.637,.723,.103),smoothstep(.27,.85,Pigment.g+.23*dab+.36*fleck));
paint=lerp(paint,herbs,ivy*Detail*.77);
float wall=smoothstep(.62,.81,Pigment.g)*smoothstep(.76,.92,Pigment.r)*(1.-ivy);
paint=lerp(paint,paint*float3(.82,1.08,1.15)+float3(.004,.037,.061),glaze*Detail);
paint+=Detail*wall*float3(.153,.094,.06)*(.89+.27*scumble);
return paint*(1.+gleam*ivy*Detail*.46);
"""
# Atlas islands use UV0. Negative coordinates keep the original glass,
# flowers, iron fittings and lamp glass outside the painted regions.
glaze_atlas="""
float useAtlas=step(0.,Layout.x);
float2 zone=step(.5,Layout);
float isRoof=(1.-zone.x)*(1.-zone.y);
float isLime=zone.x*(1.-zone.y);
float isWood=(1.-zone.x)*zone.y;
float isDoor=zone.x*zone.y;
float3 texel=Texture2DSample(Atelier,AtelierSampler,Layout).rgb;
float3 tiled=texel*float3(.735,.783,.845)+float3(.037,.021,.035);
float3 plaster=texel*float3(1.055,1.021,1.025)+float3(.036,.028,.038);
float3 timber=texel*lerp(float3(.38,.42,.6),float3(1.22,1.25,1.13),smoothstep(.26,.84,Pigment.r));
float3 enamel=texel*float3(.84,.94,1.04)+float3(.003,.026,.035);
float3 book=tiled*isRoof+plaster*isLime+timber*isWood+enamel*isDoor;
book*=1.+.168*coarse+.082*dab;
paint=lerp(paint,book,saturate(AtlasMix*useAtlas*(.936-.14*isWood)));
"""
feet="""
float2 dl=Pos.xy-BootL.xy, dr=Pos.xy-BootR.xy;
float ll=(1.-smoothstep(6.,28.,length(dl)))*saturate(BootL.z);
float rr=(1.-smoothstep(6.,28.,length(dr)))*saturate(BootR.z);
float press=max(ll,rr);
"""
sky_tint="""
float3 color=Daylight;
float isLamp=step(.974,Weight);
float3 moon=float3(.112,.177,.349);
float2 p=Pos.xy;
float bridge=length(float2(p.x-93.,abs(p.y)-192.));
float porch=length(p-float2(210.,465.));
float signpost=length(p-float2(-155.,-320.));
float pool=max(exp(-bridge*bridge*.000077),max(exp(-porch*porch*.000047),exp(-signpost*signpost*.00011)));
float3 lighting=lerp(float3(1.06,.99,.93),moon,Night);
lighting+=Night*pool*float3(1.32,.63,.21);
return lerp(color*lighting,color,isLamp);
"""
def make(name,field,brush,roots,dest=base):
    path=dest+'/Materials/M_'+name
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:mat=tools.create_asset('M_'+name,dest+'/Materials',u.Material,u.MaterialFactoryNew())
    setp(mat,two_sided=True,shading_model=u.MaterialShadingModel.MSM_DEFAULT_LIT)
    def node(kind,x,y,**kwargs):
        return setp(edit.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**kwargs)
    def connect(src,target,dest):
        source,pin=src if isinstance(src,tuple) else (src,'')
        if not edit.connect_material_expressions(source,pin,target,dest):
            raise RuntimeError(f'Cannot wire {source} {pin} to {target} {dest}')
    def output(src,prop):
        ok=edit.connect_material_property(src,'',getattr(u.MaterialProperty,'MP_'+prop))
        if not ok:raise RuntimeError('material output '+prop)
    def custom(x,y,title,code,ins):
        inputs=[setp(u.CustomInput(),input_name=k) for k in ins]
        obj=node('Custom',x,y,description=title,code=code,inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
        for k,src in ins.items():connect(src,obj,k)
        return obj
    def scalar(y,label,value):
        return node('ScalarParameter',-1560,y,parameter_name=label,default_value=value)
    def mask(y,tex):
        return node('TextureObject',-1510,y,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    pos=node('WorldPosition',-1590,-480,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    sec=node('Time',-1590,-290)
    vc=node('VertexColor',-1590,610)
    wind=wind_parameters()
    def breeze(y,key):return node('CollectionParameter',-1890,y,collection=wind,parameter_name=key)
    lag={'Canopy':.45,'Grass':.086,'Stream':-.16,'Paint':.19,'Atelier':.19}.get(name,0.)
    gust=dict(Pos=pos,Seconds=sec,Lag=scalar(-145,'Gust lag',lag),
              Speed=breeze(-350,'SpeedCM'),Strength=breeze(-135,'WindStrength'),
              Spacing=breeze(78,'GustSpacingCM'),Slope=breeze(280,'CrossSlope'))
    data=dict(gust,Field=mask(265,field))
    if name!='Stream':data['Brush']=mask(445,brush)
    if name in ('Grass','Meadow'):
        data['Roots']=mask(1640,roots)
        data['WaveContrast']=scalar(1875,'Wave contrast',1.12)
        if name=='Grass':data['Pigment']=(vc,'RGB')
        code=wave+ground+(blades if name=='Grass' else 'return albedo;')
    elif name=='Canopy':
        data.update(Pigment=(vc,'RGB'),Weight=(vc,'A'),Detail=scalar(845,'Brush contrast',1.0))
        code=wave+leaves
        setp(mat,blend_mode=u.BlendMode.BLEND_MASKED)
        uv=node('TextureCoordinate',-1570,1850)
        fringe=custom(-886,1440,'Torn leaf edges',edge,dict(Card=uv,Pos=pos,Field=data['Field'],Brush=data['Brush']))
        output(fringe,'OPACITY_MASK')
    elif name=='Stream':code=wave+stream
    else:
        data['Pigment']=(vc,'RGB')
        data['Detail']=scalar(845,'Brush contrast',1.12 if name=='Canopy' else 1.03 if name in ('Paint','Atelier') else 0)
        code=wave+object_color
        if name=='Atelier':
            data['Atelier']=node('TextureObjectParameter',-1510,1720,texture=architectural_atlas(),parameter_name='Hand painted atlas',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
            data['Layout']=node('TextureCoordinate',-1510,1960)
            data['AtlasMix']=scalar(2140,'Atlas blend',1.)
            code=code.replace('return paint*',glaze_atlas+'return paint*')
    mpc=lib.load_asset(base+'/Materials/MPC_Valley')
    def season(y,key):
        return node('CollectionParameter',-1420,y,collection=mpc,parameter_name=key)
    night=season(-780,'Night')
    snow=season(-946,'Snow')
    if name in ('Meadow','Grass'):
        left=season(1320,'LeftBoot')
        right=season(1490,'RightBoot')
    daylight=custom(-995,-345,'Painted colour',code,data)
    weather=dict(Daylight=daylight,Night=night,Weight=(vc,'A'),Pos=pos)
    shader=sky_tint
    if name in ('Grass','Meadow','Paint','Atelier','Canopy'):
        weather.update(Snow=snow,NormalWS=node('PixelNormalWS',-1290,-1160),Grain=data['Field'])
        cap="""
float grain=Texture2DSample(Grain,GrainSampler,Pos.xy/437.).r*.72+
            Texture2DSample(Grain,GrainSampler,Pos.xy/79.).r*.28;
float facing=smoothstep(.24,.9,NormalWS.z);
float coverage=smoothstep(grain*.83,grain*.83+.17,Snow)*facing*(1.-isLamp);
color=lerp(color,float3(.67,.823,.91)*(.8+.27*grain),coverage);
"""
        if name=='Canopy':
            weather.update(Slope=(vc,'B'))
            cap=cap.replace('NormalWS.z','2.*Slope-1.')
        if name=='Grass':
            # Two-sided fern and grain cards should collect the same snow
            # on either face. Let the tips of tall stalks show through.
            cap=cap.replace('smoothstep(.24,.9,NormalWS.z)','1.-.28*smoothstep(25.,68.,Pos.z)')
        if name in ('Grass','Meadow'):
            weather.update(BootL=left,BootR=right)
            cap+=feet+'''
// A soft contact wash under the courier follows both shoes.
float2 under=(dl+dr)*.5;
float ao=exp(-dot(under*float2(.031,.022),under*float2(.031,.022)));
color*=1.-.242*press-.304*ao;
'''
        shader=shader.replace('float3 moon',cap+'\nfloat3 moon')
    base_color=custom(-685,-550,'Wind, snow and lamplight',shader,weather) if name not in ('Snowfall','Motes') else daylight
    if name=='Canopy':
        diffuse=custom(-392,-675,'Diffuse wash','return Dye*.29;',dict(Dye=base_color))
        output(diffuse,'BASE_COLOR')
    else:output(base_color,'BASE_COLOR')
    ambient=.78 if name=='Canopy' else .65 if name=='Stream' else .49
    emissive='return Dye*(float3(.88,.95,1.14)*Fill+step(.974,Weight)*(2.3+Night*4.6));'
    if name=='Motes':emissive='return Dye*(1.2+24.*pow(.5+.5*sin(Seconds*2.+Pos.y*.08),3.))*(1.-Snow);'
    if name=='Snowfall':emissive='return Dye*(.68-.22*Night);'
    glow=custom(-405,170,'Cool fill and lamps',emissive,dict(Dye=base_color,Fill=scalar(995,'Fill',ambient),Weight=(vc,'A'),Night=night,Seconds=sec,Pos=pos,Snow=snow))
    output(glow,'EMISSIVE_COLOR')
    output(node('Constant',-390,-190,r=.93),'ROUGHNESS')
    output(node('Constant',-410,-315,r=.09),'SPECULAR')
    if name in ('Grass','Canopy','Paint','Atelier'):
        ins=dict(gust,Weight=(vc,'A'),Amplitude=scalar(1160,'Bend cm',{'Grass':14.,'Canopy':21.,'Paint':4.5,'Atelier':5.2}[name]))
        ins.update(Snow=snow)
        sway=wave+"""
float k=saturate(Weight*1.0625);
float eddy=.089*sin(t*2.89+xy.x*.028+xy.y*.019)+.054*sin(t*5.13+xy.y*.057-xy.x*.023);
float fast=sin(t*8.7+xy.y*.129+xy.x*.083+Pos.z*.046);
float wind=air*Amplitude*(1.-.53*Snow);
float force=.086+.94*crest-.236*tail+.49*eddy;
float3 offset=0.;
"""
        if name=='Grass':
            ins.update(BootL=left,BootR=right)
            sway+=feet+"""
float angle=force+eddy+.082*fast*(.23+crest);
float shift=wind*pow(k,1.72)*angle;
offset=float3(shift*(Slope+.17*eddy),shift,-abs(shift)*(.14+.36*abs(angle)*k));
offset+=k*float3(.63*(dl*ll+dr*rr),-14.*press-4.*Snow);
"""
        if name=='Canopy':
            ins.update(Card=uv)
            sway+="""
// Quads overlap the closed core. Their leading edges see the gust first.
float edgeWeight=smoothstep(.00,.88,length(Card));
float early=pow(saturate(.5+.5*cos(phase-.55)),7.)*power;
float tip=edgeWeight*(.57*early+.078*fast+.81*eddy-.24*tail);
float shift=wind*k*(force+tip+.33*eddy);
offset=float3(shift*Slope,shift,wind*k*(tip*.43-.28*force+eddy*.59));
"""
        if name in ('Paint','Atelier'):
            sway+="""
// Only leaf tips carry nonzero wind weights. Lamp glass uses alpha=1.
float shift=wind*k*(force+eddy+.046*fast)*(1.-step(.974,Weight));
offset=float3(-.12*shift,shift,-.22*abs(shift));
"""
        sway+='\nreturn offset;'
        output(custom(-787,690,'Wind across the valley',sway,ins),'WORLD_POSITION_OFFSET')
        if name in ('Grass','Canopy'):
            setp(mat,tangent_space_normal=False)
            output(custom(-390,440,'Upward lighting','return float3(0,0,Side);',dict(Side=node('TwoSidedSign',-715,446))),'NORMAL')
    if name=='Motes':
        output(custom(-780,530,'Sunlit dust',"""
float t=Seconds+Pos.x*.002+Pos.y*.001;
return float3(15.*sin(.67*t),29.*cos(t*.42+Pos.z*.006),17.*sin(.82*t));""",dict(Pos=pos,Seconds=sec)),'WORLD_POSITION_OFFSET')
    if name=='Snowfall':
        output(custom(-720,450,'Powder snow',"""
float t=Seconds*.88+Weight*26.;
float z=frac(Weight-Seconds*(.14+Weight*.061))*840.;
return float3(33.*sin(.52*t),68.*cos(t),lerp(-1400.,z,smoothstep(.005,.08,Snow)));""",
                      dict(Seconds=sec,Weight=(vc,'A'),Snow=snow)),'WORLD_POSITION_OFFSET')
    if '-NullRHI' not in u.SystemLibrary.get_command_line():
        errors=edit.recompile_material(mat)
        if errors:raise RuntimeError(str(errors))
    save(mat)
    u.log('MEADOW material '+name)
    return mat

def kind(group):
    if group in ('Posthouse','Belfry','PostSign'):return 'Atelier'
    if group in ('Stream','Meadow'):return group
    if group.startswith('Trees'):return 'Canopy'
    if group.startswith('Grass') or group=='Reeds':return 'Grass'
    if group=='SunSeeds':return 'Motes'
    if group=='FirstSnow':return 'Snowfall'
    if group.startswith('Courier'):return 'Enamel'
    return 'Paint'

if __name__=='__main__':
    f=texture('T_FieldNoise')
    b=texture('T_LeafStrokes')
    names=('Enamel','Paint','Atelier','Meadow','Stream','Canopy','Grass','Motes','Snowfall')
    if '-Village' in u.SystemLibrary.get_command_line():names=('Meadow','Grass','Canopy','Paint','Stream')
    if '-Finishing' in u.SystemLibrary.get_command_line():names=('Grass','Paint','Stream','Motes')
    if '-Atelier' in u.SystemLibrary.get_command_line():names=('Atelier','Meadow','Grass')
    if '-AtlasOnly' in u.SystemLibrary.get_command_line():names=('Atelier',)
    if '-WaterOnly' in u.SystemLibrary.get_command_line():names=('Stream',)
    if '-PlantingOnly' in u.SystemLibrary.get_command_line():names=('Meadow','Grass','Canopy')
    if '-GrassOnly' in u.SystemLibrary.get_command_line():names=('Grass',)
    r=texture('T_Planting','Tools/art')
    mats={k:make(k,f,b,r) for k in names}
    for p in lib.list_assets(base+'/Meshes'):
        sm=lib.load_asset(p)
        if kind(sm.get_name()[3:]) not in mats:continue
        material=mats[kind(sm.get_name()[3:])]
        if sm.get_material(0)!=material:
            sm.set_material(0,material)
            save(sm)
    u.log('MEADOW PALETTE COMPLETE')
