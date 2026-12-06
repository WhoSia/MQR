// MQR 5.8: exact finite equilibrium enumeration, moment matching, and joint field response.
function run(){
 const states=Array.from({length:16},(_,n)=>{const x=Array.from({length:4},(_,i)=>((n>>i)&1)?1:-1);return {x,M:x.reduce((a,b)=>a+b,0),S:x.reduce((a,b)=>a+b,0)**2/2-2,Q:x.reduce((a,b)=>a*b,1)}});
 const norm=w=>{let z=w.reduce((a,b)=>a+b,0);return w.map(a=>a/z)}, E=(p,f)=>p.reduce((a,b,i)=>a+b*f(states[i]),0), KL=(p,q)=>p.reduce((a,b,i)=>a+b*Math.log(b/q[i]),0), TV=(p,q)=>p.reduce((a,b,i)=>a+Math.abs(b-q[i]),0)/2;
 const pair=j=>norm(states.map(x=>Math.exp(j*x.S))), tilt=(p,h)=>norm(p.map((a,i)=>a*Math.exp(h.reduce((s,t,j)=>s+t*states[i].x[j],0))));
 const mom=(p,mask)=>E(p,t=>t.x.reduce((a,b,i)=>a*((mask>>i)&1?b:1),1));
 const assert=(c,m)=>{if(!c)throw Error(m)};
 const rows=[];let tests=0, maxOld=0,maxFormula=0;
 for(const K of [0,.1,.25,.5,.75,1,1.5,2,3]){
  const p=norm(states.map(x=>Math.cosh(K*x.M))), target=E(p,x=>x.S);let lo=-2,hi=8;
  for(let i=0;i<100;i++){let j=(lo+hi)/2;if(E(pair(j),x=>x.S)<target)lo=j;else hi=j}
  const J=(lo+hi)/2,q=pair(J),Jwalsh=Math.log(Math.cosh(4*K))/8,H=(Math.log(Math.cosh(4*K))-4*Math.log(Math.cosh(2*K)))/8,qw=pair(Jwalsh);
  const c=mom(p,3),dq=mom(p,15)-mom(q,15);let localOld=0,localFormula=0;
  for(let mask=0;mask<15;mask++) localOld=Math.max(localOld,Math.abs(mom(p,mask)-mom(q,mask)));
  for(const h1 of [-1,-.25,0,.25,1])for(const h2 of [-1,-.25,0,.25,1]){
   const a=tilt(p,[h1,h2,0,0]),b=tilt(q,[h1,h2,0,0]),v=Math.tanh(h1)*Math.tanh(h2),pred=v*dq/(1+c*v);
   for(const mask of [1,2,4,8]){localOld=Math.max(localOld,Math.abs(mom(a,mask)-mom(b,mask)));tests++}
   if(h1===0||h2===0)for(const mask of [3,5,6,9,10,12]){localOld=Math.max(localOld,Math.abs(mom(a,mask)-mom(b,mask)));tests++}
   localFormula=Math.max(localFormula,Math.abs(mom(a,12)-mom(b,12)-pred));tests++;
  }
  maxOld=Math.max(maxOld,localOld);maxFormula=Math.max(maxFormula,localFormula);
  assert(localOld<1e-12&&localFormula<1e-12,"moment/tilt identity");assert(K===0||dq<0,"fourth moment sign");assert(KL(p,q)<=KL(p,qw)+1e-12,"KL optimality");
  rows.push({K,J,Jwalsh,H,c,fourthP:mom(p,15),fourthQ:mom(q,15),deltaFourth:dq,KL:KL(p,q),KLwalsh:KL(p,qw),TV:TV(p,q),TVwalsh:TV(p,qw),jointAtOne:Math.tanh(1)**2*dq/(1+c*Math.tanh(1)**2),oldError:localOld,formulaError:localFormula});
 }
 return {rows,tests,maxOld,maxFormula,scope:"enumerated equilibrium distributions and calibrated exponential tilt; no physical sample"};
}
console.log(JSON.stringify(run(),null,2));
