// MQR 5.8: equal variance, unequal fourth moment and cumulative variance shift.
function experiment(){
 const seed0=491207, reps=1000;let seed=seed0;
 const rng=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)+.5)/4294967296;
 function normal(){return Math.sqrt(-2*Math.log(rng()))*Math.cos(2*Math.PI*rng())}
 function sample(n,scale){
  let s2=0,s4=0,s8=0,r2=0,r4=0,r8=0;
  for(let i=0;i<n;i++){let x=normal()*(scale?Math.sqrt(3)*rng():1),r=normal(),y=x+r,u=y*y,v=r*r;s2+=u;s4+=u*u;s8+=u*u*u*u;r2+=v;r4+=v*v;r8+=v*v*v*v;}
  return {m2:s2/n,m4:s4/n,v2:(s4-s2*s2/n)/(n-1),v4:(s8-s4*s4/n)/(n-1),r2:r2/n,r4:r4/n,rv2:(r4-r2*r2/n)/(n-1),rv4:(r8-r4*r4/n)/(n-1)}
 }
 const rows=[];
 for(const n of [256,1024,4096])for(const scale of [false,true]){
  let k2=0,k4=0,r2=0,r4=0,m2=0,m4=0;
  for(let i=0;i<reps;i++){const a=sample(n,false),b=sample(n,scale),z=1.95996398454;
   k2+=Math.abs(a.m2-b.m2)>z*Math.sqrt((a.v2+b.v2)/n);
   k4+=Math.abs(a.m4-b.m4)>z*Math.sqrt((a.v4+b.v4)/n);
   r2+=Math.abs(a.r2-b.r2)>z*Math.sqrt((a.rv2+b.rv2)/n);
   r4+=Math.abs(a.r4-b.r4)>z*Math.sqrt((a.rv4+b.rv4)/n);
   m2+=b.m2-a.m2;m4+=b.m4-a.m4;
  }
  rows.push({n,scenario:scale?"equal_variance_scale_mixture":"null",reps,secondReject:k2/reps,fourthReject:k4/reps,trueResidualSecondReject:r2/reps,trueResidualFourthReject:r4/reps,meanSecondDifference:m2/reps,meanFourthDifference:m4/reps});
 }
 // rank-one variance interventions: each has a blind plane, their intersection may be a point.
 const basis=[[1,0,0],[0,1,0],[0,0,1]],b=[1,2,-1],rank=[];
 for(let k=1;k<=3;k++){let count=0;
  for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)for(let l=-2;l<=2;l++){const d=[i,j,l];if(basis.slice(0,k).every(z=>z.reduce((s,v,t)=>s+v*d[t],0)===0))count++;}
  rank.push({directions:k,gridCandidates:count,expected:5**(3-k)});
 }
 if(!rank.every(r=>r.gridCandidates===r.expected))throw Error("kernel count");
 return {seed:seed0,rows,rank,exact:{EA2:1,EA4:1.8,baselineY2:2,postY2:2,baselineY4:12,postY4:14.4},scope:"known-zero means and known true residual, asymptotic two-sample moment z tests; no ICP package or empirical samples"};
}
console.log(JSON.stringify(experiment(),null,2));
