// Synthetic Gaussian illustration, not fMRI data or a general GSR model.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};const alphas=[.25,1,4];const examples=[];
 for(let m=2;m<=12;m++){const J=Array.from({length:m},()=>Array(m).fill(1/m)),P=J.map((r,i)=>r.map((v,j)=>+(i===j)-v));const mult=(a,b)=>a.map(r=>b[0].map((_,j)=>r.reduce((s,v,k)=>s+v*b[k][j],0)));for(let a of alphas){let S=P.map((r,i)=>r.map((v,j)=>v+a*J[i][j])),Q=mult(mult(P,S),P),err=Math.max(...Q.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-P[i][j]))));assert(err<1e-12,"projection");let raw=S[0][1]/S[0][0],res=Q[0][1]/Q[0][0];assert(Math.abs(raw-(a-1)/(m-1+a))<1e-12&&Math.abs(res+1/(m-1))<1e-12,"corr");examples.push({m,alpha:a,raw,res,error:err});}}
 let state=20261202;const u=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return(state+.5)/4294967296},norm=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
 const tests=[];for(let noiseVar of [0,1,4])for(let n of [32,128,512]){let conf=alphas.map(()=>[0,0,0]);for(let i=0;i<3;i++)for(let rep=0;rep<500;rep++){let sum=0;for(let j=0;j<n;j++){let z=norm()*Math.sqrt(alphas[i]+noiseVar);sum+=z*z;}let scores=alphas.map(a=>n*Math.log(a+noiseVar)+sum/(a+noiseVar));let k=scores.indexOf(Math.min(...scores));conf[i][k]++;}tests.push({noiseVar,n,confusion:conf,accuracy:conf.reduce((s,r,i)=>s+r[i],0)/1500});}
 return {examples,tests,baseline:1/3,alias:[{alpha:.25,noiseVar:3.75,total:4},{alpha:1,noiseVar:3,total:4},{alpha:4,noiseVar:0,total:4}]};
}
console.log(JSON.stringify(run(),null,2));
