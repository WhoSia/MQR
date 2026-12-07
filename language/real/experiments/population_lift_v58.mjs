// MQR 5.8: population mixture and intervention-version contrasts
function run(){
 const W=[[1,1,1],[2,1,1],[1,2,1]],counts=[];
 for(let k=1;k<=3;k++){let n=0;for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)for(let c=-2;c<=2;c++)if(W.slice(0,k).every(w=>w[0]*a+w[1]*b+w[2]*c===0))n++;counts.push(n)}
 if(counts.join()!= "19,5,1")throw Error("unexpected count");
 const K=[[.9,.1],[.1,.9],[.5,.5]],d=K.map(r=>r[0]-r[1]), dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
 const examples=[0,.001,.01,.05,.1,.2,1/3].map(e=>{const weights=[[1/3,1/3,1/3],[1/3+e,1/3-e,1/3],[1/3,1/3+e,1/3-e]];const contrasts=weights.map(w=>dot(w,d));const max=Math.max(...contrasts.map(Math.abs));if(Math.abs(max-1.6*e)>1e-12)throw Error("contrast");return {e,weights,contrasts,max,hiddenAtTolerance01:max<=.01}});
 return {gridOffsets:125,counts,integerWeights:W,K,d,examples,scope:"exact integer nullspace enumeration and deterministic probability calculation; no physical data"};
}
console.log(JSON.stringify(run(),null,2));
