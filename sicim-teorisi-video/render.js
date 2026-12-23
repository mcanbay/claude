// kullanım: node render.js kare t1 t2 ...   |   node render.js film
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path');
const FPS=30,OUT=process.env.OUT||'cikti';fs.mkdirSync(OUT,{recursive:true});
const open=async b=>{const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+path.join(__dirname,'film.html'));const T=await p.evaluate(()=>ready);return[p,T]};
const grab=(p,t,q)=>p.evaluate(([t,q])=>{draw(t);return cv.toDataURL('image/jpeg',q).slice(23)},[t,q]).then(s=>Buffer.from(s,'base64'));
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const[p,T]=await open(b);
 if(process.argv[2]=='kare'){for(const a of process.argv.slice(3)){const[s,u]=a.split(':');const t=u===undefined?+s:await p.evaluate(([s,u])=>TIMELINE[s-1].ses+u,[+s,+u]);fs.writeFileSync(`${OUT}/k_${a.replace(':','_')}.jpg`,await grab(p,t,.85))}await b.close();return}
 fs.writeFileSync(`${OUT}/zaman.json`,JSON.stringify({T,tl:await p.evaluate(()=>TIMELINE),caps:await p.evaluate(()=>CAPS())}));
 const N=Math.round(T*FPS),K=4,t0=Date.now();let done=0;
 await Promise.all([...Array(K).keys()].map(async k=>{const[pg]=k?await open(b):[p];const a=Math.floor(N*k/K),z=Math.floor(N*(k+1)/K);
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-an','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-vf','scale=in_range=full:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',`${OUT}/p${k}.mp4`],{stdio:['pipe','inherit','inherit']});
  for(let i=a;i<z;i++){const f=await grab(pg,i/FPS,.95);if(!ff.stdin.write(f))await new Promise(r=>ff.stdin.once('drain',r));if(++done%300==0)console.log(done,'/',N,((Date.now()-t0)/1000|0)+'s')}
  ff.stdin.end();const code=await new Promise(r=>ff.on('close',r));if(code)throw Error('ffmpeg '+code)}));
 fs.writeFileSync(`${OUT}/liste.txt`,[...Array(K).keys()].map(k=>`file 'p${k}.mp4'`).join('\n'));await b.close()})();
