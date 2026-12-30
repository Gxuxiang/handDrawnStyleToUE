"""Compile the field-journal overlays in the Trail post-process material."""
from rive.sticker_motion import transforms


def inputs(node, tex, m, u):
    result = {}
    for i, name in enumerate(['Album', 'Leaf', 'NewEntry']):
        result[name] = node('CollectionParameter', -1700, 825+i*150,
                            collection=m, parameter_name=name)
    for i, (slot, name, src) in enumerate([
            ('BookArt','T_AlbumBook','art'), ('InkNotes','T_AlbumNotes','art'),
            ('Specimens','T_AlbumSpecies','art'), ('PageSheet','T_JournalPage','rive'),
            ('SparkSheet','T_JournalSpark','rive')]):
        result[slot] = node('TextureObject', -1700, 1300+i*220, texture=tex(name,True,src),
                             sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    return result


def scrap(pos, size, uv, scale=1.5, strength='1.'):
    return """
    {
        float2 patchQ=bookPx-float2("""+pos+""");
        if(all(patchQ>=0.) && all(patchQ<float2("""+size+"""))){
            float2 patchUV=(float2("""+uv+""")+patchQ*"""+str(scale)+""")/2048.;
            float4 note=Texture2DSampleLevel(InkNotes,InkNotesSampler,patchUV,0.);
            col=lerp(col,pow(abs(note.rgb),1./2.2),note.a*("""+strength+"""));
        }
    }
"""


def gameplay():
    return """
    float2 bookPx=px;
    bool recorded=NewEntry>.005 && points>.5;
    float subjectId=clamp(points-(recorded?1.:0.),0.,5.);
    float stampBounce=recorded?6.*sin(18.*NewEntry)*smoothstep(.72,1.,NewEntry):0.;
    if(!victory || recorded){
    """+scrap('victory?688.:79.,(victory?152.:111.)+stampBounce','224,52',
              'subjectId*336.,recorded?1508.:1430.')+"""
    }
    """+scrap('victory?728.:1240.,victory?691.:812.','144,74','1180,1750')


def spread():
    return """
if(Album.x>.001){
    // Album=(open,page,count); Leaf=(turn direction,turn progress,sticker progress).
    float amount=smoothstep(0.,1.,Album.x);
    float2 bookPx=(v*float2(1600.,900.)-float2(800.,450.))/(.9+.1*amount)
                  +float2(800.,450.-44.*(1.-amount));
    float3 backdrop=col;
    col*=float3(.41,.35,.30);
    float2 bookUV=(bookPx-float2(80.,90.))/float2(1440.,720.);
    if(all(bookUV>=0.) && all(bookUV<1.)){
        float4 pagePaper=Texture2DSampleLevel(BookArt,BookArtSampler,bookUV,0.);
        col=lerp(col,pow(abs(pagePaper.rgb),1./2.2),pagePaper.a);
    }
    float oldPage=clamp(round(Album.y),0.,5.);
    float direction=round(Leaf.x);
    float newPage=clamp(oldPage+direction,0.,5.);
    float turnFrame=floor(saturate(Leaf.y)*31.+.5);
    bool turning=abs(direction)>.5 && oldPage!=newPage;
    // Each page changes under the opaque part of the turning leaf.
    float leftIndex=(turning && turnFrame>=(direction>0.?28.:3.))?newPage:oldPage;
    float rightIndex=(turning && turnFrame>=(direction>0.?3.:28.))?newPage:oldPage;
    bool found=fmod(floor(Album.w/exp2(leftIndex)),2.)>.5;
    float2 noteOrigin=float2(680.*fmod(rightIndex,3.),715.*floor(rightIndex/3.));
"""+scrap('828,160','544,572','noteOrigin.x,noteOrigin.y',1.25)+"""
    // Specimen cutout, with the keyframed motion measured in the Rive runtime.
    // Hold the incoming sticker at its first Rive pose until the leaf settles.
    float stickerFrame=turning?(leftIndex==newPage?0.:63.):saturate(Leaf.z)*63.;
    if(!found)stickerFrame=63.;
    if(bookPx.x>=180. && bookPx.x<790. && bookPx.y>=150. && bookPx.y<740.){
"""+transforms()+"""
        float2 fromCenter=bookPx-float2(505.,430.);
        float2 mount=fromCenter-leafOffset;
        float ca=cos(leafAngle),sa=sin(leafAngle);
        float2 mountSize=max(leafScale,.01)*float2(420.,350.);
        float2 artUV=float2(mount.x*ca+mount.y*sa,mount.y*ca-mount.x*sa)/mountSize+.5;
        if(all(artUV>=0.) && all(artUV<1.)){
            float2 cellOrigin=float2(fmod(leftIndex,3.),floor(leftIndex/3.));
            float2 uvS=(cellOrigin+artUV)*float2(672.,560.)/2048.;
            float shade=Texture2DSampleLevel(Specimens,SpecimensSampler,uvS-float2(.002,.004),0.).a;
            float4 drawing=Texture2DSampleLevel(Specimens,SpecimensSampler,uvS,0.);
            float3 wings=found?pow(abs(drawing.rgb),1./2.2):float3(.28,.34,.30);
            col=lerp(col,float3(.31,.21,.13),shade*.34);
            col=lerp(col,wings,drawing.a);
        }
        if(found && stickerFrame<63.){
            float2 inBurst=fromCenter/float2(500.,455.)+.5;
            if(all(inBurst>=0.) && all(inBurst<1.)){
                float sparkIndex=floor(stickerFrame);
                float2 grid=float2(fmod(sparkIndex,8.),floor(sparkIndex/8.));
                float4 sparks=Texture2DSampleLevel(SparkSheet,SparkSheetSampler,(grid+inBurst)/8.,0.);
                col=lerp(col,pow(abs(sparks.rgb),1./2.2),sparks.a);
            }
        }
        if(!found){
"""+scrap('457,382','96,96','1410,1750')+"""
        }
"""+scrap('393,635','224,50','336.*leftIndex,found?1592.:1667.')+"""
    }
    if(turning){
        float2 leafUV=(bookPx-float2(200.,150.))/float2(1200.,600.);
        if(direction<0.)leafUV.x=1.-leafUV.x;
        if(all(leafUV>=0.) && all(leafUV<1.)){
            float2 tile=float2(fmod(turnFrame,4.),floor(turnFrame/4.));
            float4 turningPaper=Texture2DSampleLevel(PageSheet,PageSheetSampler,
                (tile+clamp(leafUV,.002,.998))/float2(4.,8.),0.);
            col=lerp(col,pow(abs(turningPaper.rgb),1./2.2),turningPaper.a);
        }
    }
    // The mirrored paper pointer aims left at the corresponding numbered tab.
    float2 tabQ=float2(1492.-bookPx.x,bookPx.y-(196.+85.*rightIndex));
    if(all(tabQ>=0.) && all(tabQ<52.)){
        float4 pointerArt=Texture2DSampleLevel(InkNotes,InkNotesSampler,
            (float2(1580.,1750.)+tabQ*2.)/2048.,0.);
        col=lerp(col,pow(abs(pointerArt.rgb),1./2.2),pointerArt.a);
    }
"""+scrap('410.,795.','780,66','0.,found?1750.:1849.')+"""
    col=lerp(backdrop,col,amount);
}
"""

