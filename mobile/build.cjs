const fs=require('node:fs'),path=require('node:path'),{execFileSync:run}=require('node:child_process');
process.chdir(__dirname);
const bin=fs.existsSync('node_modules/esbuild')?'./node_modules/':'../.seal-tools/node_modules/';
const esbuild=require(bin+'esbuild');
const old='../Seal The Ice Circle 0.4.1 Inferno Patch/';
const data='assets/';
if(!fs.existsSync(data+'props.json')){
  const props={};
  for(const name of ['seal_body','seal_tail','seal_flipper','sofa','kettle','cup','plate','lamp','pillow','blanket','toilet','sink']){
    const vs=[null],out=props[name]={};let part;
    for (const line of fs.readFileSync(old+'resources/models/liminal/'+name+'.obj','utf8').trim().split(/\r?\n/)){
      const [key,...v]=line.split(' ');
      if(key==='v')vs.push(v.map(e=>Math.round(e*10000)/10000));
      if(key==='usemtl')part=out[v[0]]??={v:[],i:[],idx:new Map()};
      if(key==='f'){
        const f=v.map(t=>{const p=vs[+t.split('/')[0]],k=p.join();
          if(!part.idx.has(k)){part.idx.set(k,part.v.length/3);part.v.push(...p)}return part.idx.get(k)});
        for(let i=2;i<f.length;i++)part.i.push(f[0],f[i-1],f[i]);
      }
    }
    for(const group of Object.values(out))delete group.idx;
  }
  fs.writeFileSync(data+'props.json',JSON.stringify(props));
}
const sounds={};
for(const f of fs.readdirSync(data).filter(f=>f!=='steps.mp3'&&/\.(mp3|wav)$/.test(f)))sounds[f.slice(0,-4)]=fs.readFileSync(data+f).toString('base64');
// Explicit module map so builds do not search parent directories for package files.
const local={name:'seal',setup(build){
  build.onResolve({filter:/.*/},args=>{
    const f=args.path==='three'?bin+'three/build/three.module.js':args.path.startsWith('three/')?bin+args.path:path.resolve(args.importer?path.dirname(args.importer):'.',args.path);
    return {path:path.resolve(f),namespace:'seal'};
  });
  build.onLoad({filter:/.*/,namespace:'seal'},({path:f})=>({contents:fs.readFileSync(f),loader:f.endsWith('.json')?'json':'js'}));
}};
async function compile(){
const embedded={}
for(const f of fs.readdirSync('assets/maps')){
 if(f.endsWith('_256.jpg'))embedded[f.slice(0,-4)]=fs.readFileSync('assets/maps/'+f).toString('base64')
}
if(Object.keys(embedded).length!==24)throw Error('Incomplete fallback materials')
const js=(await esbuild.build({plugins:[local],entryPoints:['src/game.js'],bundle:true,minify:true,write:false,format:'iife',target:'chrome80',
 nodePaths:[path.resolve(bin)],define:{BASE_MAPS:JSON.stringify(embedded),POLAR_IMAGE:JSON.stringify('data:image/png;base64,'+fs.readFileSync('assets/polar.png').toString('base64')),POLAR_SHADER:JSON.stringify(fs.readFileSync('assets/ocean.glsl','utf8')),PHOTO_DATA:JSON.stringify('data:image/png;base64,'+fs.readFileSync('assets/negative.png').toString('base64')),GAME_AUDIO:JSON.stringify(sounds),QA:process.argv.includes('--qa')?'true':'false'}})).outputFiles[0].text;
const html=fs.readFileSync('src/ui.html','utf8').replace('SAVE_SEAL',()=> 'data:image/png;base64,'+fs.readFileSync('assets/save_pup.png').toString('base64')).replace('/*CSS*/',()=>fs.readFileSync('src/game.css','utf8')).replace('/*CODE*/',()=>js.replace(/<\/script/gi,'<\\/script')).replace('<!--LICENSE-->',()=> '<!--\n'+fs.readFileSync(bin+'three/LICENSE','utf8')+'\n-->');
const output=process.argv.includes('--qa')?'../.seal-tools/stic091qa':'web'
fs.mkdirSync(output,{recursive:true});fs.writeFileSync(output+'/index.html',html);
fs.mkdirSync(output+'/maps',{recursive:true})
for(const file of fs.readdirSync('assets/maps')){
 if(file.endsWith('_256.jpg'))continue
 const id=file.slice(0,-4)
 fs.writeFileSync(output+'/maps/'+id+'.js','window.sealMap("'+id+'","'+fs.readFileSync('assets/maps/'+file).toString('base64')+'")')
}
console.log('Game built',Math.round(html.length/1024),'KiB',Object.keys(sounds));
}
compile().catch(e=>{console.error(e.message);process.exitCode=1})
