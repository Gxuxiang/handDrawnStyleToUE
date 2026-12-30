// Rive CLI renders both atlases. The third pass measures its actual sticker transform.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const staging = path.resolve(__dirname,'../../Saved/RiveWork');
const cliArg = process.argv[2] || 'rive';
const cli = /[\\/]/.test(cliArg) ? path.resolve(cliArg) : cliArg;
const {createCanvas,loadImage}=require(require.resolve('@napi-rs/canvas',{paths:[staging]}));
const project=path.join(__dirname,'Album');
const temp=path.join(staging,'AlbumBake');
fs.mkdirSync(temp,{recursive:true});
fs.copyFileSync(path.join(project,'rive.yaml'),path.join(temp,'rive.yaml'));

const page = {name:'Page',w:512,h:256,cols:4,count:32,fps:40};
const glints = {name:'Spark',w:128,h:128,cols:8,count:64,fps:64};

function play({name,count,fps,w,h},mode) {
    for (const key of ['Page','Spark']) {
        let xml=fs.readFileSync(path.join(project,key+'.rml'),'utf8');
        // Only the artwork shown in the editor as an example is hidden. The
        // keyed parent remains intact and drives the registration markers.
        xml=xml.replace('<Node name="Proof"','<Node opacity="0" name="Proof"');
        if(mode==='pose'){
            xml=xml.replace('<Node name="Register" opacity="0"','<Node name="Register" opacity="1"')
                   .replace('<Node name="Radiance"','<Node opacity="0" name="Radiance"');
        }
        const matte=mode==='white'?'FFFFFFFF':'FF000000';
        xml=xml.replace('</Artboard>', '<Fill><SolidColor colorValue="'+matte+'"/></Fill></Artboard>');
        fs.writeFileSync(path.join(temp,key+'.rml'),xml);
    }
    const stream=[];
    for(let i=0;i<count;i++) {
        if(i)stream.push('advance '+1000/fps+'ms');
        stream.push('screenshot '+name+'-'+mode+'-'+i+'.png');
    }
    const status=execFileSync(cli,['.','--commands','--artboard='+name,'--fit=fill','--viewport='+2*w+'x'+2*h],{
        cwd:temp,encoding:'utf8',input:stream.join('\n')+'\n',windowsHide:true,stdio:['pipe','pipe','pipe']});
    assert.equal((status.match(/^ok screenshot/gm)||[]).length,count,status.slice(-550));
    assert(!/^err /m.test(status),status.slice(-550));
}

async function pixels(ctx,name,mode,i){
    const image=await loadImage(path.join(temp,name+'-'+mode+'-'+i+'.png'));
    ctx.drawImage(image,0,0);
    return ctx.getImageData(0,0,image.width,image.height).data;
}

async function atlas(spec) {
    const {name,count,w,h,cols}=spec;
    play(spec,'black');
    play(spec,'white');
    const sample=createCanvas(2*w,2*h).getContext('2d');
    const output=createCanvas(cols*w,(count/cols)*h);
    const ctx=output.getContext('2d');
    const tile=ctx.createImageData(w,h);
    const rgba=tile.data;
    const areas=[];
    let border=0;
    for(let i=0;i<count;i++) {
        const black=await pixels(sample,name,'black',i);
        const white=await pixels(sample,name,'white',i);
        let area=0;
        for(let y=0;y<h;y++)for(let x=0;x<w;x++){
            let a=0,r=0,g=0,b=0;
            for(let j=0;j<2;j++)for(let k=0;k<2;k++){
                const p=4*((2*y+j)*2*w+2*x+k);
                a+=255-((white[p]-black[p])+(white[p+1]-black[p+1])+(white[p+2]-black[p+2]))/3;
                r+=black[p];g+=black[p+1];b+=black[p+2];
            }
            const q=4*(y*w+x);
            rgba[q]=a?r*255/a:0;
            rgba[q+1]=a?g*255/a:0;
            rgba[q+2]=a?b*255/a:0;
            rgba[q+3]=a/4;
            area+=rgba[q+3];
            if(!x || !y || x===w-1 || y===h-1) border=Math.max(border,rgba[q+3]);
        }
        areas.push(Math.round(area/255));
        ctx.putImageData(tile,i%cols*w,Math.floor(i/cols)*h);
    }
    console.log(name,'area by frame',areas.join(' '),'max border alpha',border);
    assert.equal(border,0);
    assert(areas[0]<5 && areas.at(-1)<5 && Math.max(...areas)>100);
    fs.writeFileSync(path.join(__dirname,'T_Journal'+name+'.png'),output.toBuffer('image/png'));
}

async function captureMotion() {
    const spec={...glints,w:500,h:455};
    play(spec,'pose');
    const w=2*spec.w,h=2*spec.h;
    const sample=createCanvas(w,h).getContext('2d');
    const result=[];
    for(let i=0;i<spec.count;i++){
        const buf=await pixels(sample,'Spark','pose',i);
        const basis=[];
        // Three circles precisely mark the origin and basis vectors 112 px
        // away. Integrating each colour footprint gives subpixel positions.
        for(let channel=0;channel<3;channel++){
            let weight=0,sx=0,sy=0;
            for(let j=channel;j<buf.length;j+=4){
                const v=buf[j];
                if(!v)continue;
                const p=j>>2;
                weight+=v;
                sx+=v*((p%w)+.5);
                sy+=v*(Math.floor(p/w)+.5);
            }
            assert(weight>10000,'Missing marker '+channel+' on frame '+i);
            basis.push([sx/weight/2,sy/weight/2]);
        }
        const [[x,y],[a,b],[c,d]]=basis;
        const pose=[x-250,y-227.5,Math.atan2(b-y,a-x),Math.hypot(a-x,b-y)/112,Math.hypot(c-x,d-y)/112];
        assert(Math.abs(Math.atan2(x-c,d-y)-pose[2])<.002,'Non-orthogonal sticker frame');
        result.push(pose.map(v=>Number(v.toFixed(5))));
    }
    assert(Math.abs(result[0][1])>20);
    assert(result.at(-1).every((v,j)=>Math.abs(v-(j>2?1:0))<.02),'Missing rest pose');
    fs.writeFileSync(path.join(__dirname,'StickerMotion.json'),'[\n  '+result.map(v=>JSON.stringify(v)).join(',\n  ')+'\n]\n');
    console.log('Sticker motion',result.length,'frames',result[0],'to',result.at(-1));
}
async function main() {
    await captureMotion();
    await atlas(glints);
    await atlas(page);
}
main().catch(e=>{console.error(e.stack,e.stderr?.toString().slice(-550));process.exitCode=1;});
