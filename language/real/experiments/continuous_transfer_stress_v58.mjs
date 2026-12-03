// Exact linear design variance and Monte Carlo verification; unrestricted estimator.
function run(){
 const a=.25,n=32,sigma=.1,K=4,l=4,targets=[[.5,.5**3*(.5**2-a*a)],[1,1-a*a],[.8**2/2,.8**6/6-a*a*.8**4/4]];
 const z=q=>q**3*(q*q-a*a),g=q=>K*q+l*z(q);
 let seed=20261204;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},normal=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
 const cases=[.26,.3,.5,.75].map(b=>{
  const weights=targets.map(([x,y])=>{let w=y/z(b);return [(x-b*w)/a,w]});
  const vars=(na)=>weights.map(([u,v])=>sigma*sigma*(u*u/na+v*v/(n-na)));
  const options=Array.from({length:n-1},(_,i)=>({na:i+1,variance:vars(i+1)}));
  const best=targets.map((_,j)=>options.reduce((a,b)=>b.variance[j]<a.variance[j]?b:a));
  const robust=options.map(o=>({...o,maxRelative:Math.max(...o.variance.map((v,j)=>v/best[j].variance[j]))})).sort((a,b)=>a.maxRelative-b.maxRelative)[0];
  let sq=[0,0,0],R=5000;for(let i=0;i<R;i++){let ya=g(a)+sigma*normal()/4,yb=g(b)+sigma*normal()/4;let kh=ya/a,lh=(yb-b*kh)/z(b);targets.forEach(([x,y],j)=>sq[j]+=((kh-K)*x+(lh-l)*y)**2);}
  const sd=vars(16).map(Math.sqrt),mc=sq.map(x=>Math.sqrt(x/R));if(mc.some((v,j)=>Math.abs(v/sd[j]-1)>.05))throw Error("analytic-vs-MC");
  return {b,weights,balancedSD:sd,mcRMSE:mc,optimalNa:best.map(x=>x.na),optimalSD:best.map((x,j)=>Math.sqrt(x.variance[j])),robustNa:robust.na,robustSD:robust.variance.map(Math.sqrt),maxRelativeVariance:robust.maxRelative};
 });
 const b=.75,mu=16,B=5*(a*a+b*b),h=q=>q**3*(q*q-a*a)*(q*q-b*b),lower=K-l*9*a**4/20-mu*4*B**3/(27*49);
 if(!(lower>0&&h(a)===0&&h(b)===0))throw Error("witness");
 return {cases,replicates:20000,outOfModel:{K,l,mu,a,b,lowerDerivativeBound:lower,forceAtA:g(a),forceAtB:g(b),forceAt1:[g(1),g(1)+mu*h(1)],worstAbsLowerBound:Math.abs(mu*h(1))/2}};
}
console.log(JSON.stringify(run(),null,2));
