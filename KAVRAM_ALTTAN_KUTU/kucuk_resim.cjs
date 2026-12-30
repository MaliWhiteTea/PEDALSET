// Baskı sayfasındaki küçük resimleri 3D inceleme penceresinden çeker: baski/resim/*.jpg
// Çalıştırma (baski_paketi.py'den sonra, parça değiştiyse):  NODE_PATH=<playwright'ın klasörü> CHROME=<tarayıcı> node kucuk_resim.cjs
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),K=path.join(__dirname,'baski');
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(__dirname,q.url.startsWith('/tabla/')?'tabla':'baski',path.basename(q.url.split('?')[0].replace(/\/baski\/$/,''))||'index.html');fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('html')?'text/html':f.endsWith('js')?'text/javascript':'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');await new Promise(r=>s.on('listening',r));
fs.rmSync(path.join(K,'resim'),{recursive:true,force:true});fs.mkdirSync(path.join(K,'resim'));
const b=await chromium.launch({executablePath:process.env.CHROME,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']}),p=await b.newPage({viewport:{width:320,height:240},deviceScaleFactor:2});
for(const r of JSON.parse(fs.readFileSync(path.join(K,'liste.json')))){const d=r.dosya.slice(0,-4);await p.goto(`http://127.0.0.1:${s.address().port}/baski/?${d}#incele=${r.ped[0]}/${d}`);
await p.waitForFunction(()=>document.getElementById('inc').open&&document.getElementById('idur').textContent==='');
await p.addStyleTag({content:'#inc header,#inc footer,#inc>button{visibility:hidden}'});await p.evaluate(()=>document.getElementById('itab').click());await p.mouse.move(160,120);await p.mouse.wheel(0,-170);await p.waitForTimeout(150);
await p.screenshot({path:path.join(K,'resim',d+'.jpg'),quality:82,type:'jpeg'})}
await b.close();s.close()})()
