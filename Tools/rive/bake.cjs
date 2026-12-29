// Rive itself evaluates the timelines and draws every frame.
// Node only unpacks two opaque mattes into RGBA, supersamples and packs the sheets.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const staging = path.resolve(__dirname, '../../Saved/RiveWork');
const binary = process.argv[2] || 'rive';
const cli = /[\\/]/.test(binary) ? path.resolve(binary) : binary;
const {createCanvas, loadImage} = require(require.resolve('@napi-rs/canvas', {paths:[staging]}));
const count = 64, columns = 8, cell = 128, size = cell * 2;
const working = path.join(staging, 'JournalBake');
const source = path.join(__dirname, 'Journal');
const pixels = createCanvas(size, size).getContext('2d');

fs.mkdirSync(working, {recursive:true});
fs.copyFileSync(path.join(source,'rive.yaml'),path.join(working,'rive.yaml'));
function render(matte) {
    // Rive CLI screenshots are opaque. Put a removable black/white matte
    // UNDER the same scene in both passes. Don't modify the source project.
    for (const name of ['Flutter','Stamp']) {
        const file = name + '.rml';
        const rml = fs.readFileSync(path.join(source,file),'utf8');
        const fill = '<Fill name="Matte"><SolidColor colorValue="FF'+matte+'"/></Fill>';
        fs.writeFileSync(path.join(working,file),rml.replace('</Artboard>',fill+'</Artboard>'));
    }
    for (const [name,fps] of [['Flutter',32],['Stamp',64]]) {
        const stream = [];
        for(let i=0; i<count; i++) {
            if (i>0) stream.push('advance '+1000/fps+'ms');
            stream.push('screenshot '+name+'-'+matte+'-'+i+'.png');
        }
        const output = execFileSync(cli,['.','--commands','--artboard='+name,'--fit=contain',
            '--viewport='+size+'x'+size], {
            cwd:working, windowsHide:true, input:stream.join('\n')+'\n', encoding:'utf8',
            stdio:['pipe','pipe','pipe']
        });
        assert.equal((output.match(/^ok screenshot/gm)||[]).length,count,output.slice(-550));
        assert(!/^err /m.test(output),output.slice(-550));
    }
}
async function read(name,matte,i) {
    const file = path.join(working,name+'-'+matte+'-'+i+'.png');
    const frame = await loadImage(file);
    assert.equal(frame.width, size);
    pixels.drawImage(frame,0,0);
    const bytes = pixels.getImageData(0,0,size,size).data;
    assert.equal(bytes[0],parseInt(matte.slice(0,2),16));
    return bytes;
}
async function pack(name) {
    const atlas = createCanvas(columns*cell,count/columns*cell);
    const ctx = atlas.getContext('2d');
    const tile = ctx.createImageData(cell,cell);
    const data = tile.data;
    let largest=0, smallest=Infinity, border=0;
    for(let i=0; i<count; i++) {
        const black = await read(name,'000000',i);
        const white = await read(name,'FFFFFF',i);
        let area = 0;
        for(let y=0; y<cell; y++) for(let x=0; x<cell; x++) {
            const dst = (y*cell+x)*4;
            let a=0,r=0,g=0,b=0;
            for(let j=0; j<2; j++) for(let k=0; k<2; k++) {
                const p = 4*((y*2+j)*size+x*2+k);
                const dr = white[p]-black[p];
                const dg = white[p+1]-black[p+1];
                const db = white[p+2]-black[p+2];
                a += 255 - (dr+dg+db)/3;
                r += black[p];
                g += black[p+1];
                b += black[p+2];
            }
            data[dst] = a ? r*255/a : 0;
            data[dst+1] = a ? g*255/a : 0;
            data[dst+2] = a ? b*255/a : 0;
            data[dst+3] = a/4;
            area += a;
            if(!x || !y || x===cell-1 || y===cell-1) border=Math.max(border,data[dst+3]);
        }
        largest = Math.max(largest, area);
        smallest = Math.min(smallest, area);
        ctx.putImageData(tile, (i%columns)*cell, Math.floor(i/columns)*cell);
    }
    assert(largest>1.25*smallest && largest>500000, 'Motion missing');
    assert.equal(border,0,'Artwork crosses a tile edge');
    const output = path.join(__dirname,'T_Journal'+name+'.png');
    fs.writeFileSync(output, atlas.toBuffer('image/png'));
    console.log(name, count, 'frames, visible area', Math.round(smallest/1020), '..', Math.round(largest/1020));
}
async function main() {
    render('000000');
    render('FFFFFF');
    await pack('Flutter');
    await pack('Stamp');
}
main().catch(err=>{console.error(err.message,err.stderr?.toString().slice(-500));process.exitCode=1;});
