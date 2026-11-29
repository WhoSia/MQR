// Static linear Gaussian special case; 12 cells x 1000 repetitions; seed 20261130.
function run(){
 let seed=20261130;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296;},norm=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
 const out=[];for(let sigma of [.5,2])for(let corr of [0,.25,.75])for(let n of [240,2400]){
  let agg=[0,0],sq=[0,0],abs=[],den=[],negative=0,near=0;const R=1000,beta=.2;
  for(let rep=0;rep<R;rep++){let s=[0,0,0,0],m=Array(16).fill(0);for(let i=0;i<n;i++){let h=norm(),x=h+norm(),y=beta*x+h+norm(),z=norm(),w=h+sigma*z,v=h+sigma*(corr*z+Math.sqrt(1-corr*corr)*norm()),a=[x,y,w,v];for(let j=0;j<4;j++){s[j]+=a[j];for(let k=0;k<4;k++)m[j*4+k]+=a[j]*a[k];}}
   const c=(j,k)=>m[4*j+k]/n-s[j]*s[k]/n/n;
   const D=c(0,0)*c(2,3)-c(0,2)*c(0,3),B=c(0,1)*c(2,3)-c(0,2)*c(1,3),q=B/D;const xw=(c(0,2)+c(0,3))/2,yw=(c(1,2)+c(1,3))/2,ww=(c(2,2)+2*c(2,3)+c(3,3))/4,ols=(c(0,1)*ww-xw*yw)/(c(0,0)*ww-xw*xw);
   negative+=+(D<=0);near+=+(Math.abs(D)<.1);den.push(D);abs.push(Math.abs(q-beta));for(let [j,v] of [q,ols].entries()){agg[j]+=v-beta;sq[j]+=(v-beta)**2;}
  }abs.sort((a,b)=>a-b);den.sort((a,b)=>a-b);const cc=sigma*sigma*corr,v=sigma*sigma*(1+corr)/2;out.push({sigma,corr,n,R,populationBias:[cc/(1+2*cc),v/(1+2*v)],meanBias:agg.map(x=>x/R),rmse:sq.map(x=>Math.sqrt(x/R)),correctionMedianAbsError:abs[500],correctionP95AbsError:abs[950],denominatorMedian:den[500],nonpositive:negative,nearZero:near});
 }return out;
}
console.log(JSON.stringify(run(),null,2));
