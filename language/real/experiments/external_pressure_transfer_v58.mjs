import {readFileSync} from 'node:fs';
function run(csv){
 const rows=csv.trim().split(/\r?\n/).slice(1).map(s=>{let [,t,p]=s.split(",").map(Number);return {t,p}});
 if(rows.length!==19||rows.some((r,i)=>r.t!==20*i||!(r.p>0)))throw Error("source shape");
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
 function fit(train,transform,d){
  const x=train.map(r=>transform(r.t)),y=train.map(r=>Math.log(r.p)),m=x.reduce((a,b)=>a+b,0)/x.length,sd=Math.sqrt(x.reduce((a,b)=>a+(b-m)**2,0)/x.length);
  const Q=[],R=Array.from({length:d+1},()=>Array(d+1).fill(0));for(let j=0;j<=d;j++){let v=x.map(t=>((t-m)/sd)**j);for(let k=0;k<j;k++){R[k][j]=dot(v,Q[k]);v=v.map((z,i)=>z-R[k][j]*Q[k][i]);}R[j][j]=Math.sqrt(dot(v,v));if(R[j][j]<1e-12)throw Error("rank");Q.push(v.map(z=>z/R[j][j]));}
  let b=Array(d+1).fill(0);for(let j=d;j>=0;j--){b[j]=(dot(Q[j],y)-b.slice(j+1).reduce((s,v,k)=>s+v*R[j][j+1+k],0))/R[j][j];}
  const f=t=>b.reduce((s,v,j)=>s+v*((transform(t)-m)/sd)**j,0);return {f,b,m,sd};
 }
 function metrics(rows,f){return {n:rows.length,logRMSE:Math.sqrt(rows.reduce((s,r)=>s+(f(r.t)-Math.log(r.p))**2,0)/rows.length),meanAbsRelative:rows.reduce((s,r)=>s+Math.abs(Math.exp(f(r.t))/r.p-1),0)/rows.length,absRMSE:Math.sqrt(rows.reduce((s,r)=>s+(Math.exp(f(r.t))-r.p)**2,0)/rows.length)}}
 const models=[["log_linear_C",t=>t,1],["log_quadratic_C",t=>t,2],["log_cubic_C",t=>t,3],["log_linear_inverse_K",t=>1/(t+273.15),1],["log_quadratic_inverse_K",t=>1/(t+273.15),2]];
 const splits=[{id:"high",train:rows.slice(0,11),val:rows.slice(11,15),test:rows.slice(15)},{id:"low",train:rows.slice(8),val:rows.slice(4,8),test:rows.slice(0,4)}];return splits.map(s=>{let m=models.map(([id,tr,d])=>{const a=fit(s.train,tr,d);return {id,train:metrics(s.train,a.f),validation:metrics(s.val,a.f),test:metrics(s.test,a.f),parameters:d+1,coeff:a.b,center:a.m,scale:a.sd,effectiveEnthalpyKJmol:id==="log_linear_inverse_K"?-a.b[1]/a.sd*8.314462618/1000:null,testPredictions:s.test.map(r=>({t:r.t,observed:r.p,predicted:Math.exp(a.f(r.t))}))}});return {id:s.id,selected:m.reduce((a,b)=>b.validation.logRMSE<a.validation.logRMSE?b:a).id,models:m}});
}
console.log(JSON.stringify(run(readFileSync(new URL('../../../research/data/mqr_58_pressure_rdatasets_20261203.csv',import.meta.url),'utf8')),null,2));
