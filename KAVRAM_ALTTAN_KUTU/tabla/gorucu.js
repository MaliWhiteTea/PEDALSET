/* Küçük STL görüntüleyici: WebGL, kütüphanesiz. Eksenler x sağ, y arka, z yukarı; birim mm. Kullanımı: README.md
   const g=new Gorucu(canvas,{tabla:220}); const geo=await g.yukle('parca.stl');
   g.nesneler=[{geo,x:0,y:0,a:0,renk:[.3,.6,.9]}]; g.sigdir(geo.mn,geo.mx);                                          */
(()=>{const cik=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],vek=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nok=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],bir=a=>{const l=Math.hypot(...a)||1;return a.map(q=>q/l)};
const T15=Math.tan(Math.PI/12),RAD=Math.PI/180;

/* İkili STL -> üçgenler, yumuşak normaller, keskin kenarlar, sınırlar ve tabladaki dış hat (dışbükey) */
function stlCoz(buf){const d=new DataView(buf),n=d.getUint32(80,true);if(buf.byteLength!==84+50*n)throw Error('STL');
 const P=new Float32Array(9*n),N=new Float32Array(9*n),F=[],A=[],K=new Map,id=new Int32Array(3*n),kom=[],mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
 for(let i=0;i<n;i++){const k=[];for(let j=0;j<3;j++){const v=[0,1,2].map(a=>d.getFloat32(96+50*i+12*j+4*a,true));k.push(v);P.set(v,9*i+3*j);
   for(let a=0;a<3;a++){mn[a]=Math.min(mn[a],v[a]);mx[a]=Math.max(mx[a],v[a])}
   const s=v.map(q=>Math.round(q*1e3)).join();let t=K.get(s);if(t===undefined){t=K.size;K.set(s,t);kom.push([])}id[3*i+j]=t;kom[t].push(i)}
  const c=vek(cik(k[1],k[0]),cik(k[2],k[0]));A.push(c);F.push(bir(c))}
 const KE=new Map,C=[];
 for(let i=0;i<n;i++)for(let j=0;j<3;j++){const t=[0,0,0];for(const q of kom[id[3*i+j]])if(nok(F[q],F[i])>.88)for(let a=0;a<3;a++)t[a]+=A[q][a];N.set(bir(t),9*i+3*j);
  const a=id[3*i+j],b=id[3*i+(j+1)%3],s=a<b?a+'_'+b:b+'_'+a,o=KE.get(s);
  if(o===undefined)KE.set(s,i);else if(nok(F[o],F[i])<.88)for(const w of [j,(j+1)%3])C.push(P[9*i+3*w],P[9*i+3*w+1],P[9*i+3*w+2])}
 return{P,N,C:new Float32Array(C),mn,mx,hat:disHat([...K.keys()].map(s=>s.split(',').slice(0,2).map(q=>q/1e3)))}}
function disHat(L){L.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const yari=L=>{const h=[];for(const p of L){while(h.length>1){const [a,b]=h.slice(-2);if((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])>1e-4)break;h.pop()}h.push(p)}h.pop();return h};return yari(L).concat(yari(L.reverse()))}

class Gorucu{
 constructor(cv,{tabla=220,zemin=[.914,.933,.953],tut=null,V={}}={}){Object.assign(this,{cv,tabla,zemin,tut,nesneler:[],kenar:true,izgara:true,V:{az:-35,el:28,r:200,h:[0,0,0],...V},depo:new Map,bekle:0});
  const gl=this.gl=cv.getContext('webgl',{antialias:true});if(!gl)throw Error('WebGL');
  const p=gl.createProgram();for(const [t,k] of [[gl.VERTEX_SHADER,'attribute vec3 p,n;uniform mat4 m;uniform vec3 o;uniform vec2 r;varying vec3 N;vec3 d(vec3 v){return vec3(r.x*v.x-r.y*v.y,r.y*v.x+r.x*v.y,v.z);}void main(){N=d(n);gl_Position=m*vec4(d(p)+o,1.);}'],
  [gl.FRAGMENT_SHADER,'precision mediump float;varying vec3 N;uniform vec3 c,g,s;uniform float d;void main(){if(d>.5){gl_FragColor=vec4(c,1.);return;}vec3 n=normalize(N);float i=.36+.12*n.z+.52*max(dot(n,g),0.)+.1*max(dot(n,s),0.);gl_FragColor=vec4(c*i,1.);}']]){const q=gl.createShader(t);gl.shaderSource(q,k);gl.compileShader(q);gl.attachShader(p,q)}
  gl.bindAttribLocation(p,0,'p');gl.bindAttribLocation(p,1,'n');gl.linkProgram(p);gl.useProgram(p);this.u={};for(const a of 'mcgsdor')this.u[a]=gl.getUniformLocation(p,a);
  gl.enable(gl.DEPTH_TEST);gl.enable(gl.POLYGON_OFFSET_FILL);gl.enableVertexAttribArray(0);
  const y=tabla/2,z=[];for(let i=-y;i<=y;i+=10)z.push(i,-y,0,i,y,0,-y,i,0,y,i,0);this.cizgi=this.tampon(new Float32Array(z));
  this.levha=this.tampon(new Float32Array([-y,-y,0,y,-y,0,y,y,0,-y,-y,0,y,y,0,-y,y,0]));this.cerceve=this.tampon(new Float32Array([-y,-y,0,y,-y,0,y,-y,0,y,y,0,y,y,0,-y,y,0,-y,y,0,-y,-y,0]));
  this.kontrol();new ResizeObserver(()=>this.ciz()).observe(cv)}
 tampon(a){const gl=this.gl,b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);return{b,n:a.length/3}}
 yukle(url){let s=this.depo.get(url);if(!s){s=fetch(url).then(y=>{if(!y.ok)throw Error(y.status);return y.arrayBuffer()}).then(b=>{const q=stlCoz(b);return{...q,p:this.tampon(q.P),n:this.tampon(q.N),c:this.tampon(q.C)}});this.depo.set(url,s);s.catch(()=>this.depo.delete(url))}return s}
 goz(){const a=this.V.az*RAD,e=this.V.el*RAD,y=[Math.cos(e)*Math.cos(a),Math.cos(e)*Math.sin(a),Math.sin(e)],s=[-Math.sin(a),Math.cos(a),0];return{y,s,u:vek(y,s)}}
 ciz(){if(!this.bekle)this.bekle=requestAnimationFrame(()=>{this.bekle=0;this.simdi()})}
 simdi(){const {gl,cv,V,u:U}=this,o=Math.min(devicePixelRatio||1,2),w=cv.clientWidth,h=cv.clientHeight;if(!w||!h)return;
  if(cv.width!==Math.round(w*o)||cv.height!==Math.round(h*o)){cv.width=Math.round(w*o);cv.height=Math.round(h*o)}
  gl.viewport(0,0,cv.width,cv.height);gl.clearColor(...this.zemin,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const {y,s,u}=this.goz(),E=V.h.map((q,i)=>q+y[i]*V.r),f=1/T15,x=f*h/w,[n,k]=this.derinlik(E,y),A=(k+n)/(n-k),B=2*k*n/(n-k),M=[];
  for(let i=0;i<3;i++)M.push(s[i]*x,u[i]*f,y[i]*A,-y[i]);M.push(-nok(s,E)*x,-nok(u,E)*f,-nok(y,E)*A+B,nok(y,E));
  gl.uniformMatrix4fv(U.m,false,M);gl.uniform3fv(U.g,bir([0,1,2].map(i=>y[i]+.5*u[i]-.5*s[i])));gl.uniform3fv(U.s,bir([0,1,2].map(i=>.5*y[i]+.4*u[i]+s[i])));
  const bag=(b,i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,b.b);gl.vertexAttribPointer(i,3,gl.FLOAT,false,0,0)},duz=(b,c,t)=>{bag(b,0);gl.uniform3fv(U.c,c);gl.drawArrays(t,0,b.n)},yer=(x,y,a)=>{gl.uniform3f(U.o,x,y,0);gl.uniform2f(U.r,Math.cos(a*RAD),Math.sin(a*RAD))};
  gl.uniform1f(U.d,1);yer(0,0,0);gl.disableVertexAttribArray(1);
  if(this.izgara){if(V.el>0){gl.depthMask(false);duz(this.levha,[.965,.973,.98],gl.TRIANGLES);gl.depthMask(true)}gl.polygonOffset(1,1);duz(this.cizgi,[.8,.84,.88],gl.LINES);duz(this.cerceve,[.45,.52,.6],gl.LINES)}
  gl.polygonOffset(1,1);
  for(const q of this.nesneler){yer(q.x||0,q.y||0,q.a||0);gl.uniform1f(U.d,0);gl.enableVertexAttribArray(1);bag(q.geo.p,0);bag(q.geo.n,1);gl.uniform3fv(U.c,q.renk);gl.drawArrays(gl.TRIANGLES,0,q.geo.p.n);
   gl.disableVertexAttribArray(1);gl.uniform1f(U.d,1);if(this.kenar&&q.geo.c.n)duz(q.geo.c,q.cizgi||[.07,.16,.27],gl.LINES)}}
 /* Yakın ve uzak sınır sahneye göre: dar aralık, arkadaki çizgilerin öne sızmasını önler */
 derinlik(E,y){let a=1e9,b=1;const ekle=(p,r)=>{const t=nok(y,cik(E,p));a=Math.min(a,t-r);b=Math.max(b,t+r)};for(const q of this.nesneler){const {mn,mx}=q.geo;ekle([q.x||0,q.y||0,(mn[2]+mx[2])/2],Math.hypot(...cik(mx,mn))/2+Math.hypot(mn[0]+mx[0],mn[1]+mx[1])/2)}
  if(this.izgara)for(const i of [-1,1])for(const j of [-1,1])ekle([i*this.tabla/2,j*this.tabla/2,0],0);return[Math.max(this.V.r*.05,a-1),b+1]}
 /* Kutuyu (mn, mx) görünüşe sığdırır */
 sigdir(mn,mx,pay=1.12){const b=Math.hypot(...cik(mx,mn))/2,w=this.cv.clientWidth,h=this.cv.clientHeight;this.V.h=mn.map((q,i)=>(q+mx[i])/2);this.V.r=b/Math.sin(Math.PI/12)*pay/Math.min(1,w/h||1);this.ciz()}
 isin(cx,cy){const k=this.cv.getBoundingClientRect(),{y,s,u}=this.goz(),V=this.V,a=(2*(cx-k.left)/k.width-1)*T15*k.width/k.height,b=(1-2*(cy-k.top)/k.height)*T15;return{E:V.h.map((q,i)=>q+y[i]*V.r),d:bir([0,1,2].map(i=>s[i]*a+u[i]*b-y[i]))}}
 /* Ekrandaki noktanın z yüksekliğindeki yeri; tabla yandan bakılınca null */
 zeminde(cx,cy,z=0){const {E,d}=this.isin(cx,cy);if(d[2]>-.02)return null;const t=(z-E[2])/d[2];return[E[0]+t*d[0],E[1]+t*d[1]]}
 /* Ekrandaki noktada en öndeki nesne: {q, z} ya da null */
 vur(cx,cy){const {E,d}=this.isin(cx,cy);let en=null,t0=1e9;for(const q of this.nesneler){const c=Math.cos((q.a||0)*RAD),s=Math.sin((q.a||0)*RAD),dn=(x,y)=>[c*x+s*y,-s*x+c*y],o=[...dn(E[0]-(q.x||0),E[1]-(q.y||0)),E[2]],v=[...dn(d[0],d[1]),d[2]],P=q.geo.P;
   for(let i=0;i<P.length;i+=9){const a=[P[i],P[i+1],P[i+2]],e=cik([P[i+3],P[i+4],P[i+5]],a),f=cik([P[i+6],P[i+7],P[i+8]],a),h=vek(v,f),D=nok(e,h);if(Math.abs(D)<1e-9)continue;const w=cik(o,a),m=nok(w,h)/D;if(m<0||m>1)continue;const r=vek(w,e),k=nok(v,r)/D;if(k<0||m+k>1)continue;const t=nok(f,r)/D;if(t>0&&t<t0){t0=t;en={q,z:E[2]+t*d[2]}}}}return en}
 yaklas(k){this.V.r=Math.min(3000,Math.max(8,this.V.r*k));this.ciz()}
 /* Tek parmak/sol tuş döndürür, iki parmak yakınlaştırıp kaydırır, sağ tuş kaydırır. tut(e) bir nesne döndürürse sürükleme ona gider: {oynat(e), birak(e)} */
 kontrol(){const {cv,V}=this,T=new Map;let ara=0,ort=null,elde=null;const kay=(dx,dy)=>{const {s,u}=this.goz(),k=2*V.r*T15/cv.clientHeight;V.h=V.h.map((q,i)=>q-s[i]*dx*k+u[i]*dy*k)};
  cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);T.set(e.pointerId,[e.clientX,e.clientY]);ara=0;if(T.size===1&&e.button===0&&!e.shiftKey)elde=this.tut?.(e)||null;else if(elde){elde.birak(e);elde=null}});
  const son=e=>{if(elde&&T.has(e.pointerId)){elde.birak(e);elde=null}T.delete(e.pointerId);ara=0};cv.addEventListener('pointerup',son);cv.addEventListener('pointercancel',son);cv.addEventListener('contextmenu',e=>e.preventDefault());
  cv.addEventListener('pointermove',e=>{const o=T.get(e.pointerId);if(!o)return;const dx=e.clientX-o[0],dy=e.clientY-o[1];T.set(e.pointerId,[e.clientX,e.clientY]);if(elde){elde.oynat(e);return}
   if(T.size===2){const [a,b]=[...T.values()],m=Math.hypot(a[0]-b[0],a[1]-b[1]),q=[(a[0]+b[0])/2,(a[1]+b[1])/2];if(ara){this.yaklas(ara/Math.max(m,1));kay(q[0]-ort[0],q[1]-ort[1])}ara=m;ort=q}
   else if(T.size===1){if(e.buttons&2||e.shiftKey)kay(dx,dy);else{V.az-=dx*.4;V.el=Math.min(89.9,Math.max(-89.9,V.el+dy*.4))}}this.ciz()});
  cv.addEventListener('wheel',e=>{e.preventDefault();this.yaklas(Math.exp(e.deltaY*.001))},{passive:false})}}

/* Yerleşim: dış hatlar ayıran eksenle karşılaştırılır, dönmüş parçalarda da doğrudur */
const Yerlesim={
 hat(q){const c=Math.cos((q.a||0)*RAD),s=Math.sin((q.a||0)*RAD);return q.geo.hat.map(([x,y])=>[c*x-s*y+q.x,s*x+c*y+q.y])},
 sinir(h){const x=h.map(p=>p[0]),y=h.map(p=>p[1]);return[Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)]},
 /* İki dış hattın arası en az pay mm mi? */
 ayri(A,B,pay){const a=this.sinir(A),b=this.sinir(B);if(a[2]+pay<=b[0]||b[2]+pay<=a[0]||a[3]+pay<=b[1]||b[3]+pay<=a[1])return true;
  for(const H of [A,B])for(let i=0;i<H.length;i++){const p=H[i],q=H[(i+1)%H.length],nx=q[1]-p[1],ny=p[0]-q[0],l=Math.hypot(nx,ny);if(l<1e-6)continue;let a1=1e9,a2=-1e9,b1=1e9,b2=-1e9;for(const v of A){const t=(v[0]*nx+v[1]*ny)/l;a1=Math.min(a1,t);a2=Math.max(a2,t)}for(const v of B){const t=(v[0]*nx+v[1]*ny)/l;b1=Math.min(b1,t);b2=Math.max(b2,t)}if(a2+pay<=b1||b2+pay<=a1)return true}return false},
 icinde(H,tabla){const s=this.sinir(H),y=tabla/2+.01;return s[0]>=-y&&s[1]>=-y&&s[2]<=y&&s[3]<=y},
 /* q için dolu hatların arasında boş yer bulur; bulursa q.x, q.y, q.a yazar */
 yerBul(q,dolu,tabla,pay=3){const y=tabla/2-2;let en=null;for(const a of [0,90]){const h=this.hat({...q,x:0,y:0,a}),s=this.sinir(h);
   if(s[2]-s[0]>2*y||s[3]-s[1]>2*y)continue;
   ara:for(let j=-y-s[1];j<=y-s[3]+.01;j+=3)for(let i=-y-s[0];i<=y-s[2]+.01;i+=3){const p=j+s[3]+i*.001;if(en&&p>=en.p)break ara;const w=h.map(v=>[v[0]+i,v[1]+j]);if(dolu.every(o=>this.ayri(w,o,pay))){en={p,x:Math.round(i*10)/10,y:Math.round(j*10)/10,a};break ara}}}
  if(!en)return false;q.x=en.x;q.y=en.y;q.a=en.a;return true}};
Object.assign(globalThis,{Gorucu,Yerlesim,stlCoz})})();
