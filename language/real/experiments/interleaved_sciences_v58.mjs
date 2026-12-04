function run(){
const assert=(v,m)=>{if(!v)throw Error(m)};
function check(M){
const {n,A,B,obs}=M,act=[...A,...B];
function classes(side){let labels=obs[side].slice(),ops=side===0?A:B;
for(let t=0;t<n;t++){let keys=new Map(),next=labels.map((v,i)=>{let k=[v,...ops.map(a=>labels[a[i]])].join(",");if(!keys.has(k))keys.set(k,keys.size);return keys.get(k)});let same=next.every((v,i)=>next.every((w,j)=>(v===w)===(labels[i]===labels[j])));labels=next;if(same)return labels;}throw Error("refinement");}
let C=[classes(0),classes(1)],reach=new Map([[0,[]]]),queue=[0];for(let i=0;i<queue.length;i++){let s=queue[i];act.forEach((a,j)=>{let t=a[s];if(!reach.has(t)){reach.set(t,[...reach.get(s),j]);queue.push(t);}})}
let violations=[];for(let [s,w] of reach)for(let j=0;j<act.length;j++){let side=j<A.length?1:0,t=act[j][s];if(C[side][s]!==C[side][t])violations.push({s,t,j,side,prefix:w});}
let Q=[[0,0,0,[]]],seen=new Set(["0,0,0"]),witness=null;
for(let i=0;i<Q.length&&!witness;i++){let [s,x,y,w]=Q[i];if(obs[0][s]!==obs[0][x]||obs[1][s]!==obs[1][y]){witness=w;break;}
act.forEach((a,j)=>{let next=[a[s],j<A.length?a[x]:x,j>=A.length?a[y]:y],k=next.join(",");if(!seen.has(k)){seen.add(k);Q.push([...next,[...w,j]]);}});}
assert((violations.length===0)===(witness===null),"criterion mismatch");
if(witness!==null)assert(witness.length<=2*n-2,"bound failure");
return {n,reachable:reach.size,classes:C.map(c=>new Set(c).size),violations:violations.length,witness,visited:seen.size};
}
function bits(coupled){let N=8,ix=Array.from({length:N},(_,i)=>i);return {n:N,A:[ix.map(i=>i^((coupled&&(i&4))?0:1))],B:[ix.map(i=>i^(coupled?6:2))],obs:[ix.map(i=>i&1),ix.map(i=>(i>>1)&1)]};}
const fixed=[{id:"independent",...check(bits(false))},{id:"hidden delayed cross effect",...check(bits(true))}];assert(fixed[1].witness.length===2,"delayed");
let seed=20261204;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},ri=n=>Math.floor(rnd()*n);
let results=[];for(let k=0;k<500;k++){let n=2+ri(7),ix=Array.from({length:n},(_,i)=>i),op=()=>ix.map(()=>ri(n)),M={n,A:[op(),op()],B:[op(),op()],obs:[ix.map(()=>ri(2)),ix.map(()=>ri(2))]};results.push(check(M));}
let products=[];for(let k=0;k<100;k++){let m=2+ri(3),n=2+ri(3),a=Array.from({length:m},()=>ri(m)),b=Array.from({length:n},()=>ri(n)),ix=Array.from({length:m*n},(_,i)=>i);products.push(check({n:m*n,A:[ix.map(i=>a[Math.floor(i/n)]*n+i%n)],B:[ix.map(i=>Math.floor(i/n)*n+b[i%n])],obs:[ix.map(i=>Math.floor(i/n)%2),ix.map(i=>i%n%2)]}));}assert(products.every(r=>r.witness===null),"product");
return {fixed,random:{N:500,independent:results.filter(r=>r.witness===null).length,interference:results.filter(r=>r.witness!==null).length,lengthCounts:Object.fromEntries([1,2,3,4,5,6,7,8,9,10,11,12,13,14].map(n=>[n,results.filter(r=>r.witness?.length===n).length]))},products:products.length,results};
}
console.log(JSON.stringify(run(),null,2));
