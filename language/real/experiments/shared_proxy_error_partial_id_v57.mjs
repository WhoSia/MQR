// Population Gaussian witness and asymptotic moment inversion; grid widths are descriptive, not global confidence set geometry.
function experiment(){
 const A=2,B=1.4,C=2.48,u=1,q=1.2,s=2,d=5;
 const vmin=(C*u*u-2*B*u*q+A*q*q)/(A*C-B*B);
 const low=Math.max(vmin,s-1.5),high=Math.min(s,(d+s)/2);
 function witness(v){const a=u/v,beta=(B*v-u*q)/(A*v-u*u),g=(q-beta*u)/v,ex=A-a*a*v,ey=C-beta*beta*A-2*beta*g*u-g*g*v;const c=s-v;const recon=[a*a*v+ex,beta*A+g*u,beta*beta*A+2*beta*g*u+g*g*v+ey,a*v,beta*u+g*v,v+c,v+(d-v)];const err=Math.max(...recon.map((x,i)=>Math.abs(x-[A,B,C,u,q,s,d][i])));if(err>1e-9||ex< -1e-9||ey< -1e-9||d-v<Math.abs(c)-1e-9)throw Error("invalid witness");return {v,a,beta,g,ex,ey,proxyVar:d-v,c,err};}
 const population={vmin,low,high,betaRange:[witness(low).beta,witness(high).beta],witnesses:[low,1,high].map(witness)};
 let state=20261129;const rnd=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return(state+.5)/4294967296},norm=()=>Math.sqrt(-2*Math.log(rnd()))*Math.cos(2*Math.PI*rnd());
 const pairs=[[0,1],[0,0],[2,3],[0,2],[1,3],[0,3]];
 const out=[];
 for(const sigma of [.5,2])for(const rho of [0,.25])for(const n of [240,2400]){
  let hits=[0,0,0], widths=[0,0,0],full=0,empty=0;const R=1000,cap=sigma*sigma*.5,trueBeta=.2;
  for(let rep=0;rep<R;rep++){
   const sums=[0,0,0,0],m=Array(16).fill(0);
   for(let i=0;i<n;i++){let h=norm(),x=h+norm(),y=.2*x+h+norm(),e=norm(),w=h+sigma*e,z=h+sigma*(rho*e+Math.sqrt(1-rho*rho)*norm()),a=[x,y,w,z];for(let j=0;j<4;j++){sums[j]+=a[j];for(let k=j;k<4;k++)m[j*4+k]+=a[j]*a[k];}}
   const cov=(j,k)=>m[Math.min(j,k)*4+Math.max(j,k)]/n-sums[j]*sums[k]/n/n;
   const S=pairs.map(([j,k])=>cov(j,k));let [B,A,s,u,q,v]=S;
   const V=pairs.map(([i,j])=>pairs.map(([k,l])=>cov(i,k)*cov(j,l)+cov(i,l)*cov(j,k)));
   const quad=(g,h)=>g.reduce((a,x,i)=>a+x*h.reduce((z,y,j)=>z+y*V[i][j],0),0);
   function tests(b){let f=B-b*A,g=q-b*v,G=f*s-u*g,grad=[s,-b*s,f,-g,-u,b*u],slope=[-1,b,0,0,0,0],z2=1.959963984540054**2/n;
    let aa=f*f-z2*quad(slope,slope),bb=-2*G*f-2*z2*quad(grad,slope),cc=G*G-z2*quad(grad,grad),end=aa*cap*cap+bb*cap+cc,min=Math.min(cc,end);if(aa>0){let c=-bb/(2*aa);if(c>0&&c<cap)min=Math.min(min,aa*c*c+bb*c+cc);}
    return [G*(G-f*cap)<=0,min<=0,cc<=0];
   }
   const h=tests(trueBeta);h.forEach((x,j)=>hits[j]+=+x);let count=[0,0,0];for(let i=0;i<101;i++){const t=tests(-1+2*i/100);t.forEach((x,j)=>count[j]+=+x);}count.forEach((x,j)=>widths[j]+=2*x/101);full+=+(count[1]===101);empty+=+(count[1]===0);
  }
  out.push({sigma,rho,n,R,coverage:hits.map(h=>h/R),meanGridWidth:widths.map(w=>w/R),fullGrid:full,emptyGrid:empty});
 }
 return {population,out};
}
console.log(JSON.stringify(experiment(),null,2));
