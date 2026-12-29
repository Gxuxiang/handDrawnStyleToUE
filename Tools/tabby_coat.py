"""Layered, wind-combed gouache coat for the local SK_Cat. UE 5.9 editor script."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import u, setp, save, edit, lib, tools, wave, wind_parameters, base
OUT='/Game/Trail/Tabby'
PACK='/Game/StylizedCreaturesBundle'
LAYERS=6

# The eye, eyelid and muzzle islands, inner ear, gums and whiskers need clear edges.
mask="""
// One side of this asset is laid out in the adjacent tile (U from 1 to 2).
float2 UV=frac(TexCoord);
float whisker=(1.-step(.148,UV.x))*(1.-step(.101,UV.y));
float eye=1.-smoothstep(.074,.096,length((UV-float2(.68,.49))*float2(1.,1.23)));
float muzzle=1.-smoothstep(.063,.092,length((UV-float2(.60,.411))*float2(.84,1.64)));
float iris=(1.-step(.18,UV.y))*step(.54,UV.x)*(1.-step(.72,UV.x));
float ear=(1.-step(.13,UV.x))*step(.86,UV.y);
float lips=step(.890,UV.x)*step(.887,UV.y);
float detail=saturate(eye+muzzle+iris+ear+lips+whisker);
"""
# All layers share the same UV-space noise so each clump tapers outward.
grain="""
float2 paper=UV*float2(2.31,1.55);
float wet=Texture2DSample(Grain,GrainSampler,paper).r-.5;
float2 rake=UV*float2(5.1,2.05)+float2(.13*UV.y+.032*wet,.027*wet);
float dry=Texture2DSample(Brush,BrushSampler,rake).r-.5;
float fibre=Texture2DSample(Grain,GrainSampler,UV*float2(19.6,6.4)+wet*.08).r-.5;
"""
cut=mask+grain+"""
float tuft=.52+wet*.33+dry*.68+fibre*1.09;
float hairs=smoothstep(.07,.29,tuft+.12-Layer*.60);
return Layer<.001?1.:hairs*(1.-detail);
"""
offset=wave+mask+"""
float2 furUV=UV*float2(2.31,1.55);
float patch=Texture2DSampleLevel(Grain,GrainSampler,furUV,1.).r;
float earTip=smoothstep(136.,179.,RestPos.z);
float trunk=1.-smoothstep(55.,103.,RestPos.y);
float bib=(1.-smoothstep(23.,58.,abs(RestPos.y-68.)))*(1.-smoothstep(79.,121.,RestPos.z));
float cheeks=smoothstep(17.,33.,abs(RestPos.x))*smoothstep(66.,90.,RestPos.y);
float groom=saturate(.23+.67*trunk+.46*bib+.93*cheeks-.30*earTip);
// Keep the mane under the ears short: long offset rings read as stripes edge-on.
float temple=smoothstep(48.,74.,RestPos.y)*smoothstep(92.,128.,RestPos.z);
groom*=smoothstep(20.,76.,RestPos.z)*(1.-detail)*(1.-.68*temple);
groom*=1.-.44*smoothstep(43.,68.,RestPos.y)*smoothstep(96.,117.,RestPos.z);
float depth=Layer*LengthCM*groom*(.87+.25*patch);
float3 direction=normalize(float3(Slope,1.,.07));
float ripple=.13*sin(.126*Pos.y-.041*Pos.x-Seconds*7.7)+.078*sin(Seconds*13.+.19*Pos.z);
float pressure=air*(.13+.83*crest+.29*front-.18*tail+ripple*(.39+crest));
float sway=WindBend*pressure*Layer*(1.-Snow*.34);
float3 comb=direction-N*dot(N,direction)*.76;
float3 lay=float3(0,0,-.31)*(1.-abs(N.z));
return depth*(N*(1.-.20*saturate(sway))+lay*Layer+sway*comb);
"""
paint=wave+mask+grain+"""
float3 src=Texture2DSample(Coat,CoatSampler,UV).rgb;
float warmth=smoothstep(.07,.39,src.r-src.b)*smoothstep(.055,.26,src.r);
float dab=(.23*wet+.24*dry+.17*fibre)*BrushMix*(1.-detail);
float value=saturate(src.r*.62+src.g*.38+dab);
float3 honey=lerp(float3(.221,.042,.029),float3(.75,.207,.045),smoothstep(.09,.42,value));
honey=lerp(honey,float3(1.,.532,.125),smoothstep(.40,.81,value));
float3 cream=src*float3(1.,1.02,1.075)+float3(.035,.026,.021);
float3 dye=lerp(cream,honey,warmth*.58);
float facing=saturate(dot(N,normalize(float3(-.23,.50,.84)))*.5+.5+dab);
float light=.38*smoothstep(.12,.49,facing)+.43*smoothstep(.56,.69,facing)+.19*facing;
float3 shade=lerp(float3(.62,.59,.75),float3(1.075,1.055,.948),light);
dye=dye*shade*(.96+dab*.81+.11*Layer)+float3(.032,.018,.044)*(1.-light);
float edge=pow(1.-saturate(abs(dot(N,View))),2.3);
float shine=saturate(.76+gleam*2.4+dry*.56+wet*.40);
dye+=float3(.29,.177,.071)*edge*shine*(.31+Layer)*(.4+.6*light);
dye+=float3(.22,.129,.047)*max(0.,gleam)*(.35+Layer)*light;
dye=lerp(dye,float3(.95,.83,.72),Snow*smoothstep(.28,.95,N.z)*Layer*.44);
dye=lerp(dye,src*float3(1.12,1.09,1.02),detail);
// Painted emerald iris with the catchlight from the pack. Keep the pupil dark.
float3 eyes=src*float3(1.14,1.38,1.23)+float3(.015,.06,.033)*smoothstep(.04,.27,src.g);
// An enlarged ink pupil and gouache speck stay legible in the overhead lens.
float2 lens=(UV-float2(.623,.106))*float2(1.,1.02);
float radius=length(lens);
float3 jade=lerp(float3(.042,.233,.122),float3(.47,.76,.125),smoothstep(.011,.031,radius));
jade*=.49+.51*smoothstep(-.026,.019,-lens.y);
jade=lerp(jade,float3(.012,.014,.018),1.-smoothstep(.014,.018,radius));
jade=lerp(jade,float3(.019,.034,.031),smoothstep(.029,.034,radius));
jade+=float3(2.1,2.32,2.24)*(1.-smoothstep(.004,.007,length(lens-float2(.005,.009))));
eyes=lerp(jade,eyes*.73,smoothstep(.034,.038,radius));
dye=lerp(dye,eyes,iris);
float lamp=exp(-dot(Pos.xy-float2(185,465),Pos.xy-float2(185,465))*.000037);
float3 dusk=float3(.24,.32,.55)+lamp*float3(.75,.38,.095);
return dye*lerp(float3(1.02,1.,.98),dusk,Night);
"""

def build():
    name='M_TabbyGouache'
    path=OUT+'/'+name
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:mat=tools.create_asset(name,OUT,u.Material,u.MaterialFactoryNew())
    setp(mat,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.42,
         shading_model=u.MaterialShadingModel.MSM_DEFAULT_LIT)
    edit.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    def node(k,x,y,**kw):
        return setp(edit.create_material_expression(mat,getattr(u,'MaterialExpression'+k),x,y),**kw)
    def output(src,k):
        assert edit.connect_material_property(src,'',getattr(u.MaterialProperty,'MP_'+k))
    def custom(label,code,inputs,x,y,one=False):
        kind=u.CustomMaterialOutputType
        n=node('Custom',x,y,description=label,code=code,inputs=[setp(u.CustomInput(),input_name=k) for k in inputs],
               output_type=kind.CMOT_FLOAT1 if one else kind.CMOT_FLOAT3)
        for k,v in inputs.items():assert edit.connect_material_expressions(v,'',n,k),k
        return n
    def param(k,v,y):
        return node('ScalarParameter',-1600,y,parameter_name=k,default_value=v)
    def noise(name,y):
        return node('TextureObject',-1600,y,texture=lib.load_asset(base+'/Textures/'+name),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    wind=wind_parameters()
    valley=lib.load_asset(base+'/Materials/MPC_Valley')
    def atm(k,y,mp=wind):
        return node('CollectionParameter',-2070,y,collection=mp,parameter_name=k)
    shared=dict(TexCoord=node('TextureCoordinate',-1600,-930),Layer=param('Shell',0.,-735),
                Grain=noise('T_FieldNoise',-560),Brush=noise('T_LeafStrokes',-355))
    breezy=dict(shared,Pos=node('WorldPosition',-2060,-960,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),
                Seconds=node('Time',-2050,-753),Lag=param('Gust lag',.095,-85),
                Speed=atm('SpeedCM',-586),Strength=atm('WindStrength',-378),Spacing=atm('GustSpacingCM',-165),Slope=atm('CrossSlope',39),Snow=atm('Snow',231,valley))
    cat=node('TextureObjectParameter',-1600,-1190,parameter_name='Ginger and cream',
             texture=lib.load_asset(PACK+'/Textures/Cat/T_Cat_Rd_D'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    tint=custom('Ginger, cream and broken light',paint,dict(breezy,Coat=cat,N=node('PixelNormalWS',-1610,545),
                View=node('CameraVectorWS',-1610,681),Night=atm('Night',453,valley),BrushMix=param('Brush contrast',0.88,153)),-1050,-870)
    output(custom('Diffuse pigment','return Dye*.73;',dict(Dye=tint),-494,-625),'BASE_COLOR')
    output(custom('Skylight','return Dye*float3(.51,.52,.56);',dict(Dye=tint),-494,-421),'EMISSIVE_COLOR')
    output(custom('Tuft taper',cut,shared,-715,55,True),'OPACITY_MASK')
    output(custom('Gust along the coat',offset,dict(breezy,N=node('VertexNormalWS',-1620,906),
                RestPos=node('PreSkinnedPosition',-1620,1090),LengthCM=param('Fur length cm',6.2,1270),WindBend=param('Wind bend',1.33,1450)),-975,586),'WORLD_POSITION_OFFSET')
    output(node('Constant',-385,-221,r=.94),'ROUGHNESS')
    output(node('Constant',-385,-93,r=.08),'SPECULAR')
    errors=edit.recompile_material(mat)
    if errors:raise RuntimeError(str(errors))
    save(mat)
    for i in range(1,LAYERS+1):
        key='MI_Tuft_%02d'%i
        mi=lib.load_asset(OUT+'/'+key) if lib.does_asset_exist(OUT+'/'+key) else tools.create_asset(key,OUT,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        edit.set_material_instance_parent(mi,mat)
        edit.set_material_instance_scalar_parameter_value(mi,'Shell',i/LAYERS)
        edit.update_material_instance(mi)
        save(mi)
    u.log('MEOW fur materials complete')

if __name__=='__main__':build()
