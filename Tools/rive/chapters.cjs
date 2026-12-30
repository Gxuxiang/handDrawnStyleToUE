// Render the travel map and end-of-stage motion to a single 8 × 8 RGBA sheet.
// All shapes and keyframes live in Chapters/*.rml. The only compositing here is
// recovering transparency from Rive CLI's opaque black and white screenshots.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const work = path.resolve(__dirname, '../../Saved/RiveWork');
const cliArg = process.argv[2] || 'rive';
const cli = /[\\/]/.test(cliArg) ? path.resolve(cliArg) : cliArg;
const {createCanvas, loadImage} = require(require.resolve('@napi-rs/canvas', {paths:[work]}));
const temp = path.join(work, 'ChapterBake');
const src = path.join(__dirname, 'Chapters');
const artboards = ['Locator', 'Laurel'];
const columns = 8, tile = 128, frames = 32, fps = 40;
const viewport = tile * 2;
fs.mkdirSync(temp, {recursive:true});
fs.copyFileSync(path.join(src, 'rive.yaml'), path.join(temp, 'rive.yaml'));

function render(name, matte) {
    const fill = '<Fill><SolidColor colorValue="FF'+matte+'"/></Fill>';
    for (const board of artboards) {
        const file = board+'.rml';
        const xml = fs.readFileSync(path.join(src,file),'utf8');
        fs.writeFileSync(path.join(temp,file), xml.replace('</Artboard>',fill+'</Artboard>'));
    }
    const commands = [];
    for (let i=0; i<frames; ++i) {
        if (i) commands.push('advance '+1000/fps+'ms');
        commands.push('screenshot '+name+'-'+matte+'-'+i+'.png');
    }
    const output = execFileSync(cli, ['.', '--commands', '--artboard='+name, '--fit=fill',
        '--viewport='+viewport+'x'+viewport], {
        cwd:temp, encoding:'utf8', input:commands.join('\n')+'\n',
        windowsHide:true, stdio:['pipe','pipe','pipe']
    });
    assert.equal((output.match(/^ok screenshot/gm)||[]).length, frames, output.slice(-500));
    assert(!/^err /m.test(output), output.slice(-500));
}

const ctx = createCanvas(viewport,viewport).getContext('2d');
async function pixels(name, matte, i) {
    const image = await loadImage(path.join(temp, name+'-'+matte+'-'+i+'.png'));
    assert.equal(image.width,viewport);
    assert.equal(image.height,viewport);
    ctx.drawImage(image,0,0);
    return ctx.getImageData(0,0,viewport,viewport).data;
}

async function bake() {
    const sheet = createCanvas(columns*tile, frames*artboards.length/columns*tile);
    const target = sheet.getContext('2d');
    const cell = target.createImageData(tile,tile);
    const data = cell.data;
    for (const [index, name] of artboards.entries()) {
        render(name,'000000');
        render(name,'FFFFFF');
        const areas = [];
        let edge = 0, centre = 0;
        for (let i=0; i<frames; ++i) {
            const black = await pixels(name,'000000',i);
            const white = await pixels(name,'FFFFFF',i);
            let area = 0;
            // Resolve each block of four samples in premultiplied space.
            for (let y=0; y<tile; ++y) for (let x=0; x<tile; ++x) {
                let r=0, g=0, b=0, a=0;
                for (let v=0; v<2; ++v) for (let u=0; u<2; ++u) {
                    const p = 4*((2*y+v)*viewport+2*x+u);
                    r += black[p]; g += black[p+1]; b += black[p+2];
                    a += 255-((white[p]-black[p])+(white[p+1]-black[p+1])+(white[p+2]-black[p+2]))/3;
                }
                const q = 4*(y*tile+x);
                data[q] = a ? r*255/a : 0;
                data[q+1] = a ? g*255/a : 0;
                data[q+2] = a ? b*255/a : 0;
                data[q+3] = a/4;
                area += data[q+3];
                if (!x || !y || x===tile-1 || y===tile-1) edge = Math.max(edge,data[q+3]);
                if ((x-63.5)**2+(y-63.5)**2 < 27**2) centre = Math.max(centre,data[q+3]);
            }
            areas.push(Math.round(area/255));
            const n = i + index*frames;
            target.putImageData(cell, n%columns*tile, Math.floor(n/columns)*tile);
        }
        console.log(name, 'area in pixels', areas.join(' '), 'max edge alpha',edge,'max centre alpha',centre);
        assert.equal(edge,0,'Bleed into an adjacent tile');
        if (name==='Locator') assert.equal(centre,0,'The location number would be obscured');
        assert(areas[0]<32 && areas.at(-1)>800 && Math.max(...areas)>areas.at(-1));
    }
    fs.writeFileSync(path.join(__dirname,'T_ChapterMotion.png'),sheet.toBuffer('image/png'));
}
bake().catch(error => {
    console.error(error.stack, error.stderr?.toString().slice(-600));
    process.exitCode=1;
});
