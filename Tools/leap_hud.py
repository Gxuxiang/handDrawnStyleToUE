"""Post-process overlay. Convert world points through the actual perspective lens."""
from leap_layout import GRAVITY,WARNING,DEPTH,LANES,WALL_DEPTH,COURT_DEPTH

def stamp(origin,uv,wh):
    return """
{
    float2 local=px-("""+origin+""");
    if(all(local>=0.)&&all(local<float2("""+wh+"""))){
        float4 paper=Texture2DSampleLevel(Notebook,NotebookSampler,(float2("""+uv+""")+local)/1024.,0.);
        col=lerp(col,pow(abs(paper.rgb),1./2.2),paper.a);
    }
}
"""

def platforms():
    parts=[]
    for room,(center,_,walls) in enumerate(LANES,1):
        for left,right,top in walls:
            parts.append(f"""
            if(Lesson.x=={room}. && abs(pt.x-({DEPTH}.))<{WALL_DEPTH+8}. &&
               pt.y>{center+left-12}. && pt.y<{center+right+12}. && pt.z<{top}.)
                stopHere=true;
            """)
    return ''.join(parts)

def shader():
    code="""
if(Lesson.x>=1.){
    struct FJumpLens {
        float2 at(float3 worldPos) {
            float4 cp=mul(float4(worldPos+DFDemote(PrimaryView.PreViewTranslation),1.),PrimaryView.TranslatedWorldToClip);
            return float2(800.,450.)+float2(800.,-450.)*cp.xy/max(1.,cp.w);
        }
    };
    FJumpLens lens;
    float2 px=v*float2(1600.,900.);
    float2 paws=lens.at(Paws.xyz);
    float2 mid=lens.at(Paws.xyz+float3(0,0,44));
    float cue=round(Lesson.y);
    float2 rel=px-mid;
    float kick=Arc.w;
    if(kick>0.){
        float k=saturate(kick/.29);
        float2 d=(px-paws)*float2(1.,2.9);
        float rim=abs(length(d)-44.-(1.-k)*64.);
        float mark=sin(atan2(d.y,d.x)*13.+k);
        col=lerp(col,cue==4.?float3(.56,1.,.96):float3(1.,.95,.64),
           k*(1.-smoothstep(2.,5.,rim))*smoothstep(-.6,.4,mark));
    }
    if(Lesson.x==3. && cue<7.5){
        [unroll] for(int j=0;j<2;++j){
            float4 bee=j==0?HoneyA:HoneyB;
            float2 cen=lens.at(bee.xyz);
            float2 p=px-cen;
            float radius=length(p)/max(1.,cen.y-lens.at(bee.xyz+float3(0.,0.,@R@)).y)*.84;
            float teeth=cos(atan2(p.y,p.x)*34.+2.*Clock);
            float danger=saturate(bee.w);
            float3 heat=lerp(float3(1.,.86,.42),float3(1.,.28,.13),danger);
            float edge=1.-smoothstep(.008,.025,abs(radius-1.));
            col=lerp(col,heat,edge*smoothstep(-.4,.25,teeth)*(.52+.42*danger));
            col=lerp(col,heat,(1.-smoothstep(.86,1.,radius))*(.035+.13*danger));
            if(danger>0.){
                float2 q=p+float2(0.,72.+3.*sin(Clock*21.));
                float ex=min(length(q-float2(0.,clamp(q.y,-13.,0.))),length(q-float2(0.,10.)));
                col=lerp(col,float3(.55,.13,.04),1.-smoothstep(5.,7.,ex));
                col=lerp(col,float3(1.,.96,.52),1.-smoothstep(2.,4.,ex));
            }
        }
    }
    // Use the same world-space launch vector as BP_LeapCat. The orbit
    // changes projection, never the stored aim of a stationary player.
    if(Lesson.z>.5){
        float radius=length(rel);
        if(Lesson.z>1.5) col=lerp(col,float3(.07,.29,.36),.28*smoothstep(100.,720.,radius));
        float a=atan2(rel.x,-rel.y);
        float rim=abs(radius-98.);
        float progress=step(frac(a/6.2831853+1.),Paws.w);
        col=lerp(col,float3(.08,.28,.26),.82*(1.-smoothstep(4.,6.,rim)));
        col=lerp(col,Lesson.z>1.5?float3(.69,1.,.90):float3(1.,.84,.42),progress*(1.-smoothstep(2.,3.5,rim)));
        float endTime=(Arc.z+sqrt(Arc.z*Arc.z+4.*@G@*max(0.,Paws.z)))/(2.*@G@);
        float2 finish=lens.at(Paws.xyz+float3(Arc.xy*endTime,-Paws.z));
        if(abs(rel.x)<max(140.,abs(finish.x-paws.x)+90.)){
            [loop] for(int k=1;k<=21;k++){
                float t=endTime*(k/21.);
                float3 pt=Paws.xyz+Arc.xyz*t-float3(0.,0.,@G@*t*t);
                bool stopHere=false;
                @WALLS@
                if(abs(pt.x-(@DEPTH@))>@MAXX@) break;
                float m=length(px-lens.at(pt));
                float size=(k==21 || stopHere)?8.:4.;
                float weight=smoothstep(58.,92.,radius);
                col=lerp(col,float3(.10,.28,.27),weight*(1.-smoothstep(size+1.,size+2.5,m)));
                col=lerp(col,float3(1.,.92,.52),weight*(1.-smoothstep(size-1.,size,m)));
                if(stopHere) break;
            }
        }
    }
    if(Lesson.w>0.){
        float hit=saturate((Lesson.w-.7)*2.);
        col=lerp(col,float3(1.,.29,.09),hit*(.07+.47*smoothstep(.26,.66,length(v-.5))));
    }
    if(cue>=3. && cue!=4.){
        float row=cue==5.?0.:Lesson.z>.5?1.:cue==6.?2.:cue==7.?3.:4.;
        float2 note=clamp(mid+float2(-89.,Lesson.z>.5?102.:-134.),float2(10.,119.),float2(1412.,747.));
""" + stamp("note","0.,355.+row*57.","178,52")+"""
    }
""" + stamp("float2(14,12)","0.,114.*(Lesson.x-1.)","492,112")+stamp("float2(1272,20)","512.,cue*75.","314,72")+stamp("float2(311,809)","0.,850.","978,82")+"""
}
return max(col,0.);
"""
    code=code.replace('@WALLS@',platforms()).replace('@DEPTH@',str(float(DEPTH))).replace('@MAXX@',str(float(COURT_DEPTH)))
    return code.replace('@G@',str(GRAVITY/2)).replace('@R@',str(float(WARNING)))
