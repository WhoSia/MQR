// MQR 5.8 — 1D diffusion spatial gauge, independent physical-grid finite volume.
// First run failed absolute flux tolerance 0.001 at N=512; retain it and refine to N=2048.
function experiment(){
 const pi=Math.PI,assert=(x,m)=>{if(!x)throw Error(m)};
 const profiles=[
 {name:"uniform",f:x=>x},
 {name:"asymmetric",f:x=>x+.6*Math.sin(pi*x)/pi},
 {name:"symmetric",f:x=>x+.6*Math.sin(2*pi*x)/(2*pi)},
 {name:"anchored",f:x=>x+.6*Math.sin(4*pi*x)/(4*pi)}
 ];
 function solve(f,N,s,source=false){
  const h=1/N,g=Array.from({length:N},(_,i)=>1/(f((i+1)*h)-f(i*h)));
  const a=[],b=[],c=[],d=[],U0=0,UN=source?0:1;
  for(let i=1;i<N;i++){
   const cap=f((i+.5)*h)-f((i-.5)*h);
   a.push(-g[i-1]);b.push(g[i-1]+g[i]+s*cap);c.push(-g[i]);d.push((source?h:0)+(i===1?g[0]*U0:0)+(i===N-1?g[N-1]*UN:0));
  }
  for(let i=1;i<N-1;i++){const q=a[i]/b[i-1];b[i]-=q*c[i-1];d[i]-=q*d[i-1];}
  const u=Array(N+1).fill(0);u[N]=UN;u[N-1]=d[N-2]/b[N-2];for(let i=N-3;i>=0;i--)u[i+1]=(d[i]-c[i]*u[i+2])/b[i];
  const left=g[0]*(u[1]-u[0])+(source?h/2:-s*(f(h/2)-f(0))*u[0]);
  const right=g[N-1]*(u[N]-u[N-1])+(source?-h/2:s*(f(1)-f(1-h/2))*u[N]);
  return {left,right,mid:u[N/2],quarter:u[N/4],u};
 }
 const rows=[];
 for(const N of [32,128,512,2048])for(const s of [0,1,10,100])for(const p of profiles){
  const r=solve(p.f,N,s),k=Math.sqrt(s),L=s?k/Math.sinh(k):1,R=s?k/Math.tanh(k):1;
  const exact=x=>s?Math.sinh(k*p.f(x))/Math.sinh(k):p.f(x);
  rows.push({N,s,profile:p.name,left:r.left,right:r.right,maxFluxError:Math.max(Math.abs(r.left-L),Math.abs(r.right-R)),maxFieldError:Math.max(...r.u.map((u,i)=>Math.abs(u-exact(i/N)))),mid:r.mid,quarter:r.quarter});
 }
 const sourceRows=[];
 for(const N of [32,128,512,2048])for(const p of profiles){
  const r=solve(p.f,N,0,true),outRight=-r.right,expected=p.name==="asymmetric"?.5+1.2/(pi*pi):.5;
  sourceRows.push({N,profile:p.name,outLeft:r.left,outRight,expectedRight:expected,error:Math.abs(outRight-expected),balance:r.left+outRight});
  assert(Math.abs(r.left+outRight-1)<1e-8,"source energy balance");
 }
 const anchors=[0,.25,.5,.75,1];const f=profiles[3].f;
 const maxAnchorGap=Math.max(...anchors.map(x=>Math.abs(f(x)-x)));
 const hiddenGap=Math.abs(f(.125)-.125);
 const maxima=N=>Math.max(...rows.filter(r=>r.N===N).map(r=>r.maxFluxError));
 const initialGate=maxima(512)<.001;
 const fluxErrors=[32,128,512,2048].map(N=>({N,error:maxima(N)}));
 assert(fluxErrors.every((r,i)=>!i||r.error<fluxErrors[i-1].error),"flux convergence");
 assert(maxAnchorGap<1e-14&&hiddenGap>.04,"anchor negative control");
 assert(sourceRows.filter(r=>r.N===2048).every(r=>r.error<1e-5),"source convergence");
 assert(maxima(2048)<.001,"refined grid absolute tolerance");
 return {rows,sourceRows,anchorCounterexample:{anchors,maxAnchorGap,hiddenGap},initialGate:{N:512,tolerance:.001,passed:initialGate},maxFluxErrorByGrid:fluxErrors};
}
console.log(JSON.stringify(experiment(),null,2));
