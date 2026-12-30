"""Journal route map, challenge HUD and field report, composited after tonemapping.

Logical rectangles in T_ChapterUI use a 2560 grid (4096 physical pixels).
The atlas painter in art/chapters.py imports these constants without UE.
"""
PINS = [(350,547),(286,334),(568,593),(524,331),(692,476)]
PAGE = [(1360 + 560*(i%2),560*(i//2)) for i in range(5)]
MEDALS = (486, 589, 692)


def inputs(node, tex, m, u):
    result = {}
    for i, name in enumerate(['Chapter','Marks','Rewards','Instinct','Track']):
        result[name] = node('CollectionParameter', -2100, 1650 + i*150,
                            collection=m, parameter_name=name)
    for i, (slot, name, src) in enumerate([
            ('ChapterArt','T_ChapterUI','art'), ('ChapterMotion','T_ChapterMotion','rive')]):
        result[slot] = node('TextureObject', -2100, 2450 + i*220, texture=tex(name, True, src),
                            sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    return result


def piece(dst, size, src, *, scale='1.', alpha='1.', atlas='ChapterArt', point='pagePx'):
    dim = {'ChapterArt':2560, 'Badges':1024, 'InkNotes':2048}[atlas]
    return f"""
    {{
        float2 areaQ=({point})-float2({dst});
        if(all(areaQ>=0.) && all(areaQ<float2({size}))){{
            float2 regionUV=(float2({src})+areaQ*({scale}))/{dim}.;
            float4 pigment=Texture2DSampleLevel({atlas},{atlas}Sampler,regionUV,0.);
            col=lerp(col,pow(abs(pigment.rgb),1./2.2),pigment.a*({alpha}));
        }}
    }}
"""


def motion(x, y, extent, timeline, time):
    return f"""
    {{
        float2 localR=(pagePx-float2({x},{y}))/{extent}.+.5;
        float localT={time};
        if(localT>=0. && all(localR>=0.) && all(localR<1.)){{
            float n=clamp(floor(localT*40.),0.,31.)+{32*timeline}.;
            float2 cellR=float2(fmod(n,8.),floor(n/8.));
            float4 inkR=Texture2DSampleLevel(ChapterMotion,ChapterMotionSampler,(cellR+clamp(localR,.004,.996))*.125,0.);
            col=lerp(col,pow(abs(inkR.rgb),1./2.2),inkR.a);
        }}
    }}
"""


def play():
    return """
    if(Guide.z>.5){
        float focusNow=saturate(Instinct.x);
        float caught=clamp(round(Progress.x),0.,3.);
        float stateIndex=clamp(round(Instinct.z),0.,12.);
        // While the new-entry chip lingers, stay on the butterfly just caught.
        float species=clamp(round(NewEntry>.005?Album.y:Track.x),0.,5.);
        bool added=NewEntry>.005;
    """+piece('16,10','365,120','365.*chapterIndex,1690')+piece(
        '260,50','30,42','620.+30.*caught,0.',atlas='Badges')+piece(
        '39,123','224,52','336.*species,added?1508.:1430.',scale='1.5',atlas='InkNotes')+"""
        if(stateIndex>.5){
    """+piece('22,174','335,55','335.*fmod(stateIndex-1.,4.),1810.+55.*floor((stateIndex-1.)/4.)')+"""
        }
    """+piece('1340,92','230,60','1780,1920')+"""
        if(pagePx.x<=1445.+102.*focusNow){
    """+piece('1445,103','105,20','2015.,Instinct.y>.5?1940.:1920.')+"""
        }
    """+piece('110,810','1380,76','0.,1980.+80.*chapterIndex')+"""
    }
    if(Instinct.w>.001){
        float2 burstUv=(pagePx-float2(800.,435.))/float2(795.,540.)+.5;
        float nBurst=floor(saturate((1.20-Instinct.w)*1.42)*63.);
        if(all(burstUv>0.) && all(burstUv<1.) && nBurst<63.){
            float2 burstGrid=float2(fmod(nBurst,8.),floor(nBurst*.125));
            float4 glitter=Texture2DSampleLevel(SparkSheet,SparkSheetSampler,(burstGrid+clamp(burstUv,.005,.995))*.125,0.);
            col=lerp(col,pow(abs(glitter.rgb),1./2.2),glitter.a);
        }
            float pulse=1.-smoothstep(.95,1.35,Instinct.w);
            float2 perfectPx=pagePx+float2(0.,18.-pulse*18.);
    """+piece('610,61','380,106','1380,1810',point='perfectPx',alpha='saturate(Instinct.w*4.)*smoothstep(0.,.15,1.35-Instinct.w)')+"""
    }
"""


def select():
    s = piece('120,95','1360,700','0,0')
    for i, (x,y) in enumerate(PINS):
        best = ('Marks.x','Marks.y','Marks.z','Marks.w','Rewards.x')[i]
        s += piece(f'{x-45},{y+40}','90,32',f'0.,1240.+35.*clamp(round({best}),0.,3.)')
        s += f'    if(chapterIndex=={i}.){{\n'
        s += motion(x,y,127,0,'Chapter.z')
        s += '    }\n'
    s += """
    float2 infoPx=pagePx-float2((1.-smoothstep(0.,.22,Chapter.z))*16.,0.);
"""
    return s+piece('840,161','560,560','pageSrc.x,pageSrc.y',point='infoPx')+piece(
        '336,793','928,89','100,1240')


def results():
    s = piece('260,172','1080,540','0,700')
    # Keep the artwork and goals in sync with the corresponding map entry.
    s += piece('296,265','560,225','pageSrc.x,pageSrc.y+83.')
    s += piece('810,228','560,83','pageSrc.x,pageSrc.y')
    s += piece('810,342','560,175','pageSrc.x,pageSrc.y+310.')
    s += """
    float secsStage=clamp(floor(Progress.y),0.,999.);
    [unroll] for(int j=0;j<3;j++){
        float numeral=fmod(floor(secsStage/pow(10.,2.-j)),10.);
"""+piece('1027.+j*22.,563','30,42','620.+numeral*30.,0',atlas='Badges')+"""
    }
"""
    for i,(x,passed) in enumerate(zip(MEDALS,('1.','Rewards.y','Rewards.z'))):
        s+=f'    if({passed}>.5 && Chapter.z>{.1+i*.18:.2f}){{\n'
        s+=piece(f'846.,{378+i*43}.','34,34','1040,1240')
        s+='    }\n'
        s+=f'    if(Rewards.w>{i}.5){{\n'+motion(x,587,148,1,f'Chapter.z-{.10+.18*i:.2f}')+'    }\n'
    s+=piece('336,747','928,89','100,chapterIndex<3.5?1335.:1430.')
    return s


def render():
    return """
{
    float chapterIndex=clamp(round(Chapter.y)-1.,0.,4.);
    float2 pagePx=v*float2(1600.,900.);
    float2 pageSrc=float2(1360.+560.*fmod(chapterIndex,2.),560.*floor(chapterIndex*.5));
    if(Chapter.x<.5){
"""+play()+"""
    }else{
        col*=float3(.40,.35,.30);
        if(Chapter.x<1.5){
"""+select()+"""
        }else{
            pagePx.y+=24.*(1.-smoothstep(0.,.24,Chapter.z));
"""+results()+"""
        }
    }
}
"""
