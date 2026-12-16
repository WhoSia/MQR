function run(){
 let seed=491216;
 const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
 const ri=(a,b)=>a+Math.floor(rnd()*(b-a+1));
 const mat=(m,n,f)=>Array.from({length:m},(_,i)=>Array.from({length:n},(_,j)=>f(i,j)));
 const eye=n=>mat(n,n,(i,j)=>+(i===j));
 const tr=A=>mat(A[0].length,A.length,(i,j)=>A[j][i]);
 const mul=(A,B)=>mat(A.length,B[0].length,(i,j)=>A[i].reduce((s,x,k)=>s+x*B[k][j],0));
 const mv=(A,x)=>A.map(row=>row.reduce((s,v,j)=>s+v*x[j],0));
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const vec=n=>Array.from({length:n},()=>ri(-2,2));
 const basis=(n,i)=>Array.from({length:n},(_,j)=>+(i===j));
 const invertible=n=>{const A=eye(n);for(let k=0;k<6;k++){let i=ri(0,n-1),j=ri(0,n-2);if(j>=i)j++;const c=ri(0,1)?1:-1;A[i]=A[i].map((x,t)=>x+c*A[j][t])}return A};
 const rank=(A,tol=1e-8)=>{const M=A.map(x=>x.slice());let r=0;for(let j=0;j<M[0].length&&r<M.length;j++){let p=r;for(let i=r+1;i<M.length;i++)if(Math.abs(M[i][j])>Math.abs(M[p][j]))p=i;if(Math.abs(M[p][j])<=tol)continue;[M[p],M[r]]=[M[r],M[p]];for(let i=r+1;i<M.length;i++){let f=M[i][j]/M[r][j];for(let k=j;k<M[0].length;k++)M[i][k]-=f*M[r][k]}r++}return r};
 const cross=(F,x,y,z,w)=>F(x,y)-F(x,w)-F(z,y)+F(z,w);
 const zero=n=>Array(n).fill(0);
 const assert=(cond,msg)=>{if(!cond)throw Error(msg)};
 let maxError=0,maxAxisDifference=0,baselineSq=0,jointSq=0,rankChecks=0,queries=0,artifactChecks=0,rankBoundChecks=0,maxDerivativeError=0;
 const byRank=[];
 for(let r=0;r<=4;r++){let err=0,base=0,count=0;for(let trial=0;trial<100;trial++){
 const m=4,n=5,U=invertible(m),V=invertible(n),P=invertible(m),Q=invertible(n);
 const C=mul(mul(U,mat(m,n,(i,j)=>i===j&&i<r?1:0)),V);
 const stiffness=1+C.flat().reduce((s,v)=>s+Math.abs(v),0),gain=ri(1,4),offset=ri(-5,5);
 const E=(x,y)=>{let a=mv(P,x),b=mv(Q,y);return 3+stiffness*(dot(a,a)+dot(b,b))+dot(a,mv(C,b))};
 const E0=(x,y)=>{let a=mv(P,x),b=mv(Q,y);return 3+stiffness*(dot(a,a)+dot(b,b))};
 const F=(x,y)=>offset+gain*E(x,y),F0=(x,y)=>offset+gain*E0(x,y);
 const z=zero(m),w=zero(n);
 const H=mat(m,n,(i,j)=>cross(F,basis(m,i),basis(n,j),z,w));
 const Htrue=mul(mul(tr(P),C),Q).map(row=>row.map(v=>gain*v));
 assert(H.every((row,i)=>row.every((v,j)=>v===Htrue[i][j])),"contrast exact");
 assert(rank(H)===r,"rank");rankChecks++;
 for(let k=0;k<10;k++){const x=vec(m),y=vec(n),native=F(x,w)+F(z,y)-F(z,w),actual=F(x,y),pred=native+dot(x,mv(H,y));
 let axis=Math.max(Math.abs(F(x,w)-F0(x,w)),Math.abs(F(z,y)-F0(z,y)));maxAxisDifference=Math.max(maxAxisDifference,axis);assert(axis===0,"unilateral");
 const e=Math.abs(pred-actual),b=native-actual;maxError=Math.max(maxError,e);err+=e*e;base+=b*b;count++;queries++}
 const G=(x,y)=>E0(x,y)**2,artifact=mat(m,n,(i,j)=>cross(G,basis(m,i),basis(n,j),z,w));
 assert(rank(artifact)===1,"nonlinear artifact");artifactChecks++;
 // Smooth private-coordinate change and monotone readout g(E)=E^2 on E>0.
 // At a,b in physical coordinates: H_obs=2E*C+2 grad_a E grad_b E^T.
 const a=vec(m).map(v=>v/4),b=vec(n).map(v=>v/4);
 const En=3+stiffness*(dot(a,a)+dot(b,b))+dot(a,mv(C,b));
 const ga=a.map((v,i)=>2*stiffness*v+mv(C,b)[i]),gb=b.map((v,j)=>2*stiffness*v+mv(tr(C),a)[j]);
 const M=mat(m,n,(i,j)=>2*En*C[i][j]+2*ga[i]*gb[j]);
 assert(Math.abs(rank(M,1e-6)-r)<=1,"rank-one update bound");rankBoundChecks++;
 // Numerical chain-rule check for componentwise maps a_i=x_i+0.1x_i^3, b_j=y_j+0.2y_j^3.
 if(trial<10){const x=a,y=b,A=x.map(t=>t+.1*t**3),B=y.map(t=>t+.2*t**3);
 const scalar=(X,Y)=>{const aa=X.map(t=>t+.1*t**3),bb=Y.map(t=>t+.2*t**3);return (3+stiffness*(dot(aa,aa)+dot(bb,bb))+dot(aa,mv(C,bb)))**2};
 const ep=3+stiffness*(dot(A,A)+dot(B,B))+dot(A,mv(C,B));
 const da=A.map((v,i)=>2*stiffness*v+mv(C,B)[i]),db=B.map((v,j)=>2*stiffness*v+mv(tr(C),A)[j]);
 const h=1e-4;
 for(let i=0;i<m;i++)for(let j=0;j<n;j++){const xp=x.slice(),xm=x.slice(),yp=y.slice(),ym=y.slice();xp[i]+=h;xm[i]-=h;yp[j]+=h;ym[j]-=h;
 const num=cross(scalar,xp,yp,xm,ym)/(4*h*h),exact=(1+.3*x[i]**2)*(1+.6*y[j]**2)*(2*ep*C[i][j]+2*da[i]*db[j]);
 const relative=Math.abs(num-exact)/Math.max(1,Math.abs(exact));maxDerivativeError=Math.max(maxDerivativeError,relative);
 }}
 }baselineSq+=base;jointSq+=err;byRank.push({rank:r,worlds:100,queries:count,baselineRMSE:Math.sqrt(base/count),jointRMSE:Math.sqrt(err/count)})}
 assert(maxError<=1e-8,"heldout");assert(maxDerivativeError<.02,"chain rule numerical");
 const localRanks=[-1,0,1].map(b=>rank([[1],[2*b]]));const spanRank=rank([[1,1],[0,2]]);
 assert(localRanks.every(x=>x===1)&&spanRank===2,"local vs global rank");
 return {seed:491216,rankChecks,queries,artifactChecks,rankBoundChecks,maxError,maxAxisDifference,maxDerivativeRelativeError:maxDerivativeError,baselineRMSE:Math.sqrt(baselineSq/queries),jointRMSE:Math.sqrt(jointSq/queries),byRank,localRanks,spanRank,notes:"All exact synthetic controls passed; finite difference relative error is a numerical sanity check, not proof. Native basis and common scalar reset/readout are stipulated."}
}
console.log(JSON.stringify(run(), null, 2));
