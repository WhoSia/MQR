// MQR 5.8 — calibrated fixed-source transient transfer and joint steady invisibility.
function transientExperiment(){
 const pi=Math.PI,eps=.6,assert=(c,m)=>{if(!c)throw Error(m)};
 function inverseMap(y,m,e=eps){return y+e*Math.sin(2*pi*m*y)/(2*pi*m)}
 function f(x,m,e=eps){let l=0,h=1;for(let i=0;i<52;i++){let y=(l+h)/2;if(inverseMap(y,m,e)<x)l=y;else h=y;}return (l+h)/2}
 function H0(s){return s===0?.5:Math.tanh(Math.sqrt(s)/2)/Math.sqrt(s)}
 function H(s,m,e=eps){return H0(s)*(1+e*s/(s+(2*pi*m)**2))}
 function quad(s,m,N=32768){let k=Math.sqrt(s),sum=0;for(let i=0;i<N;i++){let y=(i+.5)/N;sum+=(s===0?y:Math.sinh(k*y)/Math.sinh(k))*(1+eps*Math.cos(2*pi*m*y))/N;}return sum}
 function solve(s,m,N,e=eps){
  const h=1/N,ys=Array.from({length:N+1},(_,i)=>i===0?0:i===N?1:f(i*h,m,e)),g=Array.from({length:N},(_,i)=>1/(ys[i+1]-ys[i]));
  const b=[],c=[],d=[];
  for(let i=1;i<N;i++){let cap=f((i+.5)*h,m,e)-f((i-.5)*h,m,e);b.push(g[i-1]+g[i]+s*cap);c.push(-g[i]);d.push(h)}
  for(let i=1;i<N-1;i++){let z=-g[i]/b[i-1];b[i]-=z*c[i-1];d[i]-=z*d[i-1]}
  const u=Array(N+1).fill(0);u[N-1]=d[N-2]/b[N-2];for(let i=N-3;i>=0;i--)u[i+1]=(d[i]-c[i]*u[i+2])/b[i];
  const right=g[N-1]*u[N-1]+h/2;
  return {right,anchors:[u[N/4],u[N/2],u[3*N/4]]}
 }
 const rows=[],grids=[];
 for(const m of [1,4,8,16,32])for(const s of [0,1,10,100,1000]){
   const exact=H(s,m),q=quad(s,m);
   rows.push({m,s,base:H0(s),exact,relativeDifference:eps*s/(s+(2*pi*m)**2),quadratureError:Math.abs(q-exact),uniformSBound:eps/(4*pi*m)});
 }
 for(const N of [128,512,2048])for(const m of [1,4,16])for(const s of [0,10,100]){
  const v=solve(s,m,N),expected=H(s,m),anchorErrors=s===0?v.anchors.map((a,i)=>{let y=f((i+1)/4,m);return Math.abs(a-(y*(1-y)/2+eps*(Math.cos(2*pi*m*y)-1)/(2*pi*m)**2))}):[];
  grids.push({N,m,s,right:v.right,error:Math.abs(v.right-expected),anchors:v.anchors,anchorErrors});
 }
 const maxQuad=Math.max(...rows.map(x=>x.quadratureError)),maxByGrid=[128,512,2048].map(N=>({N,error:Math.max(...grids.filter(r=>r.N===N).map(r=>r.error))}));
 const anchorWitness=[4,8,16,32].map(m=>({m,maxAnchorGap:Math.max(...[.25,.5,.75].map(x=>Math.abs(f(x,m)-x))),maxSteadyHeatedGap:Math.max(...[.25,.5,.75].map(x=>{let y=f(x,m);return Math.abs(y*(1-y)/2+eps*(Math.cos(2*pi*m*y)-1)/(2*pi*m)**2-x*(1-x)/2)})),conductivityAtLeft:1+eps,capacityAtLeft:1/(1+eps)}));
 assert(maxQuad<1e-7,"quadrature");assert(maxByGrid[2].error<1e-5&&maxByGrid[2].error<maxByGrid[1].error,"grid");
 assert(anchorWitness.every(x=>x.maxAnchorGap<1e-12&&x.maxSteadyHeatedGap<1e-12),"anchor");
 return {rows,grids,maxQuad,maxByGrid,anchorWitness};
}
console.log(JSON.stringify(transientExperiment(),null,2));
