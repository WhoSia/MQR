function run(){
 const integ=(r,g,z,n=8192)=>{let h=20/n,s=0;for(let i=0;i<=n;i++){let y=-10+i*h;let u=Math.exp(-(1+r)*y*y-r*z*z-g*(y**4+6*z*z*y*y+z**4));s+=(i===0||i===n?1:i%2?4:2)*u}return s*h/3};
 let rows=[],maxGauss=0,maxQuad=0;
 for(let d of [3,4,5])for(let r of [0,.2,1])for(let g of [0,.002,.001,.0005,.00025]){
  let t=2**(1-d/2),rp=4*(r+3*g/(1+r)-9*g*g/(1+r)**3),gp=2**(4-d)*(g-9*g*g/(1+r)**2);
  let err=0,quad=0;
  for(let x of [0,.25,.5,1,1.5,2]){
   let f=n=>-(2**d)*Math.log(integ(r,g,t*x,n)/integ(r,g,0,n));
   let a=f(8192),b=f(4096);
   err=Math.max(err,Math.abs(a-rp*x*x-gp*x**4));quad=Math.max(quad,Math.abs(a-b));
  }
  if(g===0)maxGauss=Math.max(maxGauss,err);maxQuad=Math.max(maxQuad,quad);
  rows.push({d,r,g,rp,gp,maxError:err,quadratureDifference:quad});
 }
 const A=[[1,1],[-1,-1]],mul=(A,x)=>A.map(row=>row.reduce((s,v,i)=>s+v*x[i],0));
 const start=[2,3],unclamped=[start,mul(A,start),mul(A,mul(A,start))];const clamped=[2,0],trajectory=[clamped];for(let i=0;i<4;i++)trajectory.push([trajectory.at(-1)[0],0]);
 if(maxGauss>1e-10||maxQuad>1e-10||unclamped[2].some(v=>v!==0))throw Error("check");
 return {rows,maxGauss,maxQuad,unclamped,clamped:trajectory,scope:"single shell numerical integration of Wilson approximate recurrence, no reproduction of nonGaussian fixed point; nilpotent matrix counterexample to replacing Euclidean contraction by spectral stability"};
}
console.log(JSON.stringify(run(),null,2));
