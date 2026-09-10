// Build-time helper. The profile itself has no Node or network dependency.
const path=require('node:path');
const fs=require('node:fs/promises');
let sharp;
try { sharp=require('sharp'); }
catch { sharp=require(path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES || '', 'sharp')); }
const root=path.resolve(__dirname,'..');
async function main(){
  for(const name of ['header','header-mobile']){
    await sharp(path.join(root,'.frames',name+'-still.svg')).png().toFile(path.join(root,'assets',name+'-still.png'));
    const folder=path.join(root,'.frames',name);
    const files=(await fs.readdir(folder)).filter(f=>f.endsWith('.svg')).sort();
    for(let i=0;i<files.length;i+=8){
      await Promise.all(files.slice(i,i+8).map(f=>sharp(path.join(folder,f)).resize(name==='header'?960:640).flatten({background:'#0d1117'}).png().toFile(path.join(folder,f.replace('.svg','.png')))));
    }
    console.log('Rendered '+name+': '+files.length+' frames');
  }
}
main().catch(e=>{console.error(e);process.exitCode=1});
