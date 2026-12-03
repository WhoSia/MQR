// Reproduce using committed public CSV tabulations.
import {readFileSync} from 'node:fs';
function run(data){
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const rms=a=>Math.sqrt(mean(a));
function fit(X,y){let cols=X[0].map((_,j)=>X.map(r=>r[j])),q=[],R=cols.map(()=>cols.map(()=>0));for(let j=0;j<cols.length;j++){let v=cols[j].slice();for(let k=0;k<j;k++){let d=mean(v.map((x,i)=>x*q[k][i]))*v.length;R[k][j]=d;v=v.map((x,i)=>x-d*q[k][i]);}let d=Math.hypot(...v);if(d<1e-10)throw Error("rank");R[j][j]=d;q.push(v.map(x=>x/d));}let beta=q.map(r=>r.reduce((s,v,i)=>s+v*y[i],0));for(let j=beta.length-1;j>=0;j--){for(let k=j+1;k<beta.length;k++)beta[j]-=R[j][k]*beta[k];beta[j]/=R[j][j];}return beta;}
const out={};
for(let [name,csv] of Object.entries(data)){
const g={};for(let line of csv.trim().split("\n").slice(1)){let [,id,x,y]=line.split(",");(g[id]??=[]).push([+x,+y]);}
let ids=Object.keys(g),models=[...Array.from({length:name==="Orange"?2:3},(_,i)=>({id:"poly"+(i+1),kind:"poly",d:i+1})),...[1,2].map(d=>({id:"log"+d,kind:"log",d})),...[.5,1,2,4].flatMap(p=>[.125,.25,.5,1,2,4,8].map(k=>({id:`hill:${p}:${k}`,kind:"hill",p,k,d:1})))];
let per={};
for(let id of ids){let rows=g[id],levels=[...new Set(rows.map(r=>r[0]))].sort((a,b)=>a-b),mid=levels.slice(2,-2),train=rows.filter(r=>mid.includes(r[0])),test=rows.filter(r=>!mid.includes(r[0])),scale=mean(mid);per[id]=models.map(m=>{let f=x=>{let z=x/scale;if(m.kind==="log")z=Math.log1p(z);if(m.kind==="hill")z=z**m.p/(z**m.p+m.k**m.p);return Array.from({length:m.d+1},(_,i)=>z**i);},b=fit(train.map(r=>f(r[0])),train.map(r=>r[1])),err=r=> (f(r[0]).reduce((s,v,i)=>s+v*b[i],0)-r[1])**2;return {id:m.id,train:mean(train.map(err)),test:mean(test.map(err)),low:mean(test.filter(r=>r[0]<mid[0]).map(err)),high:mean(test.filter(r=>r[0]>mid.at(-1)).map(err))};});}
let folds=ids.map(id=>{let others=ids.filter(i=>i!==id),select=allowed=>models.map((m,i)=>({m,i,v:mean(others.map(o=>per[o][i].test))})).filter(x=>allowed(x.m)).sort((a,b)=>a.v-b.v)[0].i;let all=select(()=>true),generic=select(m=>m.kind!=="hill"),hill=select(m=>m.kind==="hill");let own=per[id].map((m,i)=>({i,v:m.train})).sort((a,b)=>a.v-b.v)[0].i;return {id,all:per[id][all],generic:per[id][generic],hill:per[id][hill],own:per[id][own],linear:per[id][0]};});
out[name]={groups:ids.length,rows:Object.values(g).flat().length,candidates:models.length,folds,summary:Object.fromEntries(["all","generic","hill","own","linear"].map(k=>[k,{rmse:rms(folds.map(f=>f[k].test)),low:rms(folds.map(f=>f[k].low)),high:rms(folds.map(f=>f[k].high)),selected:folds.map(f=>f[k].id)}]))};
}
return out;
}
const data=Object.fromEntries(['DNase','Orange'].map(n=>[n,readFileSync(new URL('../../../research/data/mqr_58_'+n.toLowerCase()+'_rdatasets_20261204.csv',import.meta.url),'utf8')]));
console.log(JSON.stringify(run(data),null,2));
