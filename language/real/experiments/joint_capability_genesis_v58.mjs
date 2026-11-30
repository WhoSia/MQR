// Exact integer Markov parameters; physical readouts divided by two.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const mv=(A,x)=>A.map(r=>r.reduce((s,a,i)=>s+a*x[i],0n)),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0n);
 const seq=(A,b,c,N)=>{let z=b.slice(),out=[];for(let k=0;k<N;k++){out.push(dot(c,z));z=mv(A,z);}return out;};
 function model(kc){const k=BigInt(kc),a=2n+k;return [[0n,0n,1n,0n],[0n,0n,0n,1n],[-a,k,0n,0n],[k,-a,0n,0n]];}
 const B=[[0n,0n,1n,1n],[0n,0n,1n,-1n]],C=[[1n,1n,0n,0n],[1n,-1n,0n,0n]];
 const physical=[0,1,3].map(k=>({kc:k,blocks:C.map(c=>B.map(b=>seq(model(k),b,c,12).map(v=>String(v/2n)))),commonCompliance:"1/2",differentialCompliance:`1/${2+2*k}`,commonOmegaSquared:2,differentialOmegaSquared:2+2*k}));
 for(let p of physical){assert(p.blocks[0][0].join()===physical[0].blocks[0][0].join(),"old channel mismatch");assert(p.blocks[0][1].every(v=>v==="0")&&p.blocks[1][0].every(v=>v==="0"),"cross channels not zero");}
 assert(new Set(physical.map(p=>p.blocks[1][1][3])).size===3,"joint witness missing");
 let state=20261130;const rand=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return(state+.5)/4294967296};const ri=n=>Math.floor(rand()*n);const rv=()=>BigInt(ri(5)-2);
 let cells=[],same=0,diff=0,late=0,maxFirst=-1;
 for(let i=0;i<500;i++){
  let n=1+ri(5),m=i%3===0?n:1+ri(5),A=Array.from({length:n},()=>Array.from({length:n},rv)),b=Array.from({length:n},rv),c=Array.from({length:n},rv),D,e,f;
  if(i%3===0){let perm=Array.from({length:n},(_,i)=>i).reverse();D=perm.map(j=>perm.map(k=>A[j][k]));e=perm.map(j=>b[j]);f=perm.map(j=>c[j]);}
  else if(i%3===1){D=Array.from({length:m},()=>Array.from({length:m},rv));e=Array.from({length:m},rv);f=Array.from({length:m},rv);}
  else{m=n;D=A.map(r=>r.slice());D[ri(n)][ri(n)]+=1n;e=b.slice();f=c.slice();}
  let N=n+m,a=seq(A,b,c,3*N+1),z=seq(D,e,f,3*N+1),first=a.findIndex((v,k)=>v!==z[k]);
  let prefix=a.slice(0,N).every((v,k)=>v===z[k]),long=a.every((v,k)=>v===z[k]);assert(prefix===long,"bound failure");same+=+long;diff+=+!long;late+=+(first>=N);maxFirst=Math.max(maxFirst,first);cells.push({n,m,first});
 }
 const delays=[];for(let n=1;n<=12;n++){let A=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>BigInt(i===j+1))),b=Array.from({length:n},(_,i)=>BigInt(i===0)),c=Array.from({length:n},(_,i)=>BigInt(i===n-1)),a=seq(A,b,c,n+2),first=a.findIndex(x=>x!==0n);assert(first===n-1,"delay");delays.push({n,first});}
 // Exact tight example: companion matrices of same size n with different last recurrence coefficient.
 // sequence impulse h_0..h_{n-2}=0, h_{n-1}=1; recurrence h_{k+n}=lambda*h_k.
 const tight=[];for(let n=1;n<=12;n++){let A=l=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===0&&j===n-1?BigInt(l):BigInt(i===j+1))),b=Array.from({length:n},(_,i)=>BigInt(i===0)),c=Array.from({length:n},(_,i)=>BigInt(i===n-1)),a=seq(A(1),b,c,2*n+2),z=seq(A(2),b,c,2*n+2),first=a.findIndex((v,k)=>v!==z[k]);assert(first===2*n-1,"tight bound");tight.push({n1:n,n2:n,first});}
 return {physical,random:{N:500,same,diff,late,maxFirst,cells},delays,tight};
}
console.log(JSON.stringify(run(),null,2));
