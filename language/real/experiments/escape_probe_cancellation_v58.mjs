// Gaussian sufficient statistics for balanced designs.
function run(){
let seed=20261204;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},norm=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
const points=Array.from({length:16},(_,i)=>Array.from({length:4},(_,j)=>i&(1<<j)?1:-1)),faces=Array.from({length:4},(_,j)=>points.filter(x=>x[j]===1).map(x=>x.map((v,k)=>k===j?0:v))),basis=(x,m)=>x.reduce((v,z,j)=>m&(1<<j)?v*z:v,1);
let checks=0;for(const set of [points,...faces])for(let m=1;m<16;m++){if(set.reduce((s,x)=>s+basis(x,m),0)!==0)throw Error("unbalanced");checks++}
const R=10000,patterns=[[0,0,0,0],[.5,0,0,0],[.5,-.5,0,0],[.25,.25,.25,.25],[.5,.5,-.5,-.5]],cs=Math.sqrt(1/32+1/64),fs=Math.sqrt(1/8+1/64);
const rows=patterns.map(theta=>{let center=0,face=0,faceTrue=0,faceFalse=0,allTrue=0;const sum=theta.reduce((s,v)=>s+v,0);for(let i=0;i<R;i++){let ref=norm()/8,c=sum+norm()/Math.sqrt(32)-ref,tests=theta.map(v=>Math.abs(v+norm()/Math.sqrt(8)-ref)>2.497705474*fs);center+=+(Math.abs(c)>1.959964*cs);face+=+tests.some(Boolean);faceTrue+=+tests.some((h,j)=>h&&theta[j]!==0);faceFalse+=+tests.some((h,j)=>h&&theta[j]===0);allTrue+=+tests.every((h,j)=>theta[j]===0||h);}return {theta,sum,centerDetect:center/R,faceDetect:face/R,faceTrueDetect:faceTrue/R,faceFalseAny:faceFalse/R,allNonzeroDetected:theta.some(v=>v!==0)?allTrue/R:null}});
return {R,checks,costPerStrategy:96,rows,centerRank:1,faceRank:4,centerSE:cs,faceSE:fs};
}
console.log(JSON.stringify(run(),null,2));
