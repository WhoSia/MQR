function run(){
 const N=8, assert=(x,m)=>{if(!x)throw Error(m)}, pop=x=>{let n=0;for(;x;x&=x-1)n++;return n;};
 const partitions=[];
 function rec(a,max){if(a.length===N){const g=Array(max+1).fill(0);a.forEach((v,i)=>g[v]|=1<<i);partitions.push(g);return;}for(let j=0;j<=max+1;j++)rec([...a,j],Math.max(max,j));}
 rec([0],0);assert(partitions.length===4140,"Bell count");
 const targets=Array.from({length:127},(_,i)=>i+1).map(i=>i*2); // bit0=0, all nonconstant modulo complements
 const error=(p,t)=>p.reduce((s,g)=>s+Math.min(pop(g&t),pop(g&(~t))),0);
 const refine=(p,q)=>p.every(g=>q.some(h=>(g&h)===g));
 const entropy=p=>p.reduce((s,g)=>{let q=pop(g)/N;return s-q*Math.log2(q)},0);
 const bit=j=>Array.from({length:N},(_,i)=>i).reduce((s,i)=>s|(((i>>j)&1)<<i),0);
 const a=bit(0),b=bit(1),c=bit(2),xor=a^b, taskFamily=[a,b,xor];
 const taskPartition=[0,1,2,3].map(j=>(1<<j)|(1<<(j+4)));
 const fixed=partitions.filter(p=>taskFamily.every(t=>error(p,t)===0));
 assert(fixed.length===16&&partitions.every(p=>taskFamily.every(t=>error(p,t)===0)===refine(p,taskPartition)),"task quotient");
 let mergeChecks=0;for(const p of partitions)for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++){const q=p.filter((_,k)=>k!==i&&k!==j).concat(p[i]|p[j]);for(const t of targets){assert(error(p,t)<=error(q,t),"risk monotonicity");mergeChecks++;}}
 const binary=partitions.filter(p=>p.length===2);assert(binary.length===127,"binary count");
 const r=binary.map(p=>({p,h:entropy(p),errors:targets.map(t=>error(p,t))}));
 let pairCount=0,reversal=0,equalEntropy=0,strictEntropy=0,entropyOpposes=0,strictEntropyTargetComparisons=0,strictEntropyTargetReversals=0;
 for(let i=0;i<r.length;i++)for(let j=i+1;j<r.length;j++){
  const A=r[i],B=r[j];pairCount++;let lo=A.errors.some((v,k)=>v<B.errors[k]),hi=A.errors.some((v,k)=>v>B.errors[k]);if(lo&&hi)reversal++;
  if(Math.abs(A.h-B.h)<1e-12)equalEntropy++;else{strictEntropy++;let high=A.h>B.h?A:B,low=A.h>B.h?B:A;if(high.errors.some((v,k)=>v>low.errors[k]))entropyOpposes++;strictEntropyTargetComparisons+=targets.length;strictEntropyTargetReversals+=high.errors.filter((v,k)=>v>low.errors[k]).length;}
 }
 assert(reversal===pairCount,"distinct binary partitions incomparable");
 const nuisance=taskPartition,observeC=[c,255^c],observeA=[a,255^a],observeB=[b,255^b];
 const w={nuisance:{entropy:entropy(nuisance),errorC:error(nuisance,c)/N,errorA:error(nuisance,a)/N},target:{entropy:entropy(observeC),errorC:error(observeC,c)/N,errorA:error(observeC,a)/N},parity:{baseline:.5,afterA:error(observeA,xor)/N,afterB:error(observeB,xor)/N,afterBoth:error(nuisance,xor)/N}};
 return {partitions:partitions.length,targets:targets.length,fixedTaskZeroRisk:fixed.length,coarsestTaskPartition:taskPartition,mergeChecks,binary:{count:binary.length,pairCount,reversal,equalEntropy,strictEntropy,entropyOpposes,strictEntropyTargetComparisons,strictEntropyTargetReversals},witness:w};
}
console.log(JSON.stringify(run(),null,2));
