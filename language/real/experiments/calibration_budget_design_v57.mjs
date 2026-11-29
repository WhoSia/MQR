// Fixed total budget 60, target x=.6, slope 2, sigma 1; compare correct linear model vs omitted quadratic term. Calibration-only variance, t df n-2.
function allocation(){
 let seed=20261129;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/4294967296;},normal=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
 const crit={12:2.2281388519649385,24:2.0738730679,36:2.0322445093,48:2.012895599};
 function width(A,B,C){let k=[-1,1];if(Math.abs(A)<1e-12){if(Math.abs(B)>1e-12)k.push(-C/B);}else{let D=B*B-4*A*C;if(D>=0)k.push((-B-Math.sqrt(D))/(2*A),(-B+Math.sqrt(D))/(2*A));}k=k.filter(x=>x>=-1&&x<=1).sort((a,b)=>a-b);let w=0;for(let j=1;j<k.length;j++){let z=(k[j]+k[j-1])/2;if(A*z*z+B*z+C<=0)w+=k[j]-k[j-1];}return w;}
 const out=[];const N=5000,x0=.6;
 for(const curve of [0,.8])for(const design of ["spread","endpoints"])for(const n of [12,24,36,48]){
  const m=60-n,t=crit[n],x=Array.from({length:n},(_,i)=>design==="spread"?-1+2*i/(n-1):i<n/2?-1:1),S=x.reduce((s,z)=>s+z*z,0),slope=2;let hit=0,unbounded=0,w=0;
  for(let i=0;i<N;i++){const y=x.map(z=>slope*z+curve*z*z+normal()),a=y.reduce((s,z)=>s+z,0)/n,b=y.reduce((s,z,j)=>s+z*x[j],0)/S,s2=y.reduce((s,z,j)=>s+(z-a-b*x[j])**2,0)/(n-2),Y=slope*x0+curve*x0*x0+normal()/Math.sqrt(m),c=t*t*s2,A=b*b-c/S,B=2*b*(a-Y),C=(a-Y)**2-c*(1/m+1/n);hit+=+(A*x0*x0+B*x0+C<=0);unbounded+=+(A<0);w+=width(A,B,C)/N;}
  out.push({curve,design,n,m,N,coverage:hit/N,unbounded:unbounded/N,meanWidth:w});
 }return out;
}
console.log(JSON.stringify(allocation(),null,2));
