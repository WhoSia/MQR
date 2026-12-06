// Synthetic exact-orbit identities and numerical witnesses, no empirical data.
function run(){
const assert=(x,m)=>{if(!x)throw Error(m)},tau=2*Math.PI;
let maxAccelError=0,maxCenterError=0;
const rows=[];
for(const [a,b] of [[2,1.6],[2,1]]){
 const e=Math.sqrt(1-b*b/(a*a)),A=a*a-b*b;
 const cases=[["center",0,0],["right-focus",e,0],["left-focus",-e,0],["major-other",(1+e*e)/2,0],["major-below",e*e/2,0],["major-boundary",e*e,0],["minor-other",0,.8],["off-axis",.35,.30]];
 for(const [id,u,v] of cases){
  const valid=(u===0&&v===0)||(v===0&&Math.abs(u)>=A/(a*a)-1e-12)||(u===0&&Math.abs(v)>=A/(b*b)-1e-12);
  const D=E=>1-u*Math.cos(E)-v*Math.sin(E);
  const R2=E=>(a*(Math.cos(E)-u))**2+(b*(Math.sin(E)-v))**2;
  const time=E=>(E-u*Math.sin(E)+v*(Math.cos(E)-1))/tau;
  const t1=time(Math.PI/2),t2=time(Math.PI),t3=time(3*Math.PI/2);
  const uhat=Math.PI*(t3-t1-.5),vhat=Math.PI*(.5-t2);
  maxCenterError=Math.max(maxCenterError,Math.abs(uhat-u),Math.abs(vhat-v));
  for(let i=0;i<720;i++){
   const E=tau*i/720,d=D(E),dp=u*Math.sin(E)-v*Math.cos(E);
   const r=[a*Math.cos(E),b*Math.sin(E)],rp=[-a*Math.sin(E),b*Math.cos(E)];
   const acc=r.map((x,j)=>-x/d**2-rp[j]*dp/d**3);
   const pred=r.map((x,j)=>-(x-[a*u,b*v][j])/d**3);
   maxAccelError=Math.max(maxAccelError,...acc.map((x,j)=>Math.abs(x-pred[j])));
  }
  let collision=null;
  if(!valid){
   // Scan two disjoint sign-changing roots for several radius levels.
   const N=4096,vals=Array.from({length:N+1},(_,i)=>R2(i*tau/N)),lo=Math.min(...vals),hi=Math.max(...vals);
   let best=0;
   for(let k=1;k<40;k++){
    const level=lo+(hi-lo)*k/40,roots=[];
    for(let j=0;j<N;j++){
     let L=j*tau/N,H=(j+1)*tau/N,f=R2(L)-level,g=R2(H)-level;
     if(f*g<0){for(let l=0;l<50;l++){let mid=(L+H)/2,ff=R2(mid)-level;if(f*ff<=0){H=mid;}else{L=mid;f=ff;}}roots.push((L+H)/2);}
    }
    for(let i=0;i<roots.length;i++)for(let j=i+1;j<roots.length;j++){let gap=Math.abs(D(roots[i])-D(roots[j]));if(gap>best){best=gap;collision={angles:[roots[i],roots[j]],radii:roots.slice(i,i+1).concat(roots.slice(j,j+1)).map(x=>Math.sqrt(R2(x))),D:[D(roots[i]),D(roots[j])],gap};}}
   }
   assert(collision&&collision.gap>1e-5,"missing equal-radius witness");
  }
  if(id.includes("focus"))for(let k=0;k<720;k++)assert(Math.abs(Math.sqrt(R2(tau*k/720))-a*D(tau*k/720))<1e-10,"focus relation");
  rows.push({a,b,e,id,u,v,valid,timing:[t1,t2,t3],reconstructed:[uhat,vhat],collision});
 }
}
assert(maxAccelError<1e-10&&maxCenterError<1e-12,"identities");
return {rows,maxAccelError,maxCenterError,accelerationChecks:rows.length*720,valid:rows.filter(x=>x.valid).length,invalid:rows.filter(x=>!x.valid).length};
}
console.log(JSON.stringify(run(),null,2));
