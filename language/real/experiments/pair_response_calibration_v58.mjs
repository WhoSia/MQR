// MQR 5.8: unknown local intervention weights, nonlocal leakage, and finite samples.
function experiment(){
 const assert=(c,m)=>{if(!c)throw Error(m)};
 const c=Math.tanh(1)**2,dP=c*c,J=.36049640001225625;
 const xs=Array.from({length:16},(_,i)=>{let x=Array.from({length:4},(_,j)=>i>>j&1?1:-1);return {x,A:x[0]*x[1],B:x[2]*x[3],S:(x.reduce((a,b)=>a+b,0)**2-4)/2}});
 const norm=p=>{let z=p.reduce((a,b)=>a+b,0);return p.map(v=>v/z)}, E=(p,f)=>p.reduce((a,b,i)=>a+b*f(xs[i]),0), P=norm(xs.map(z=>Math.cosh(z.x.reduce((a,b)=>a+b,0)))), Q=norm(xs.map(z=>Math.exp(J*z.S))), dQ=E(Q,z=>z.A*z.B), beta=d=>(d-c*c)/(1-c*c);
 let seed=491208;const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 let maxErr=0;
 for(const p of [P,Q])for(let i=0;i<500;i++){
  const w=Array.from({length:4},()=>Math.exp(8*rnd()-4));
  const t=norm(p.map((v,j)=>v*w[(xs[j].x[0]>0?1:0)+(xs[j].x[1]>0?2:0)]));
  const a=E(t,z=>z.A),b=E(t,z=>z.B),d=E(p,z=>z.A*z.B);
  maxErr=Math.max(maxErr,Math.abs(b-c-beta(d)*(a-c)));
 }
 function reweight(p,lambda,eta){return norm(p.map((v,i)=>v*Math.exp(lambda*xs[i].A+eta*xs[i].B)))}
 // for fixed target A, solve lambda analytically using masses of tilted A strata.
 function atA(p,a,eta){const tilted=reweight(p,0,eta),m=E(tilted,z=>z.A),lambda=Math.atanh(a)-Math.atanh(m);return {lambda,eta,p:reweight(p,lambda,eta)}}
 const leakage=[];
 for(const a of [-.6,-.1,.1,.6,.9]){
  const target=c;let lo=-10,hi=10;for(let k=0;k<80;k++){const eta=(lo+hi)/2;if(E(atA(Q,a,eta).p,z=>z.B)<target)lo=eta;else hi=eta;}
  const t=atA(Q,a,(lo+hi)/2);
  leakage.push({a,unleakedB:c+beta(dQ)*(a-c),targetB:target,lambda:t.lambda,eta:t.eta,actualA:E(t.p,z=>z.A),actualB:E(t.p,z=>z.B)});
 }
 // exact binomial distribution up to numerical normalization: recurrence outward from mode.
 function sampler(n,mean){const p=(1+mean)/2,m=Math.floor((n+1)*p),w=new Float64Array(n+1);w[m]=1;
  for(let k=m;k>0;k--)w[k-1]=w[k]*k/(n-k+1)*(1-p)/p;
  for(let k=m;k<n;k++)w[k+1]=w[k]*(n-k)/(k+1)*p/(1-p);
  let sum=0;for(let k=0;k<=n;k++){sum+=w[k];w[k]=sum}
  return ()=>{let u=rnd()*sum,l=0,h=n;while(l<h){const mid=(l+h)>>1;if(w[mid]<u)l=mid+1;else h=mid}return 2*l/n-1};
 }
 const rows=[],reps=3000;
 for(const n of [256,4096,65536])for(const span of [.2,1.2])for(const model of ["P","Q"]){
  const a0=-span/2,a1=span/2,betaTrue=beta(model==="P"?dP:dQ),other=beta(model==="P"?dQ:dP);
  const b0=c+betaTrue*(a0-c),b1=c+betaTrue*(a1-c);
  const draws=[a0,a1,b0,b1].map(m=>sampler(n,m));
  const eps=Math.sqrt(2*Math.log(8/.05)/n),tol=4*eps;let coverage=0,power=0,width=0,sign=0,empty=0;
  for(let i=0;i<reps;i++){
   const [a,b,u,v]=draws.map(f=>f()),dx=b-a,dy=v-u;
   coverage+=Math.abs(dy-betaTrue*dx)<=tol;power+=Math.abs(dy-other*dx)>tol;
   if(Math.abs(dx)<1e-15){if(Math.abs(dy)>tol){empty++;continue;}width+=2;continue;}
   const z1=(dy-tol)/dx,z2=(dy+tol)/dx,l=Math.max(-1,Math.min(z1,z2)),h=Math.min(1,Math.max(z1,z2));if(l>h){empty++;continue;}width+=h-l;sign+=l>0||h<0;
  }
  rows.push({n,span,model,reps,coverage:coverage/reps,rejectOther:power/reps,meanWidth:width/(reps-empty),empty,excludeZero:sign/reps,eps});
 }
 assert(maxErr<1e-12,"local invariance");assert(leakage.every(r=>Math.abs(r.actualA-r.a)<1e-12&&Math.abs(r.actualB-r.targetB)<1e-12),"leakage");
 return {seed:491208,c,dP,dQ,betaP:beta(dP),betaQ:beta(dQ),randomWeights:1000,maxErr,leakage,rows,scope:"exact local reweighting and independent binomial sampling; Hoeffding confidence set; not physical"};
}
console.log(JSON.stringify(experiment(),null,2));
