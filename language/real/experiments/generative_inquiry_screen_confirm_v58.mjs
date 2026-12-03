// Exact Gaussian sufficient-statistic simulation, not physical data.
function run(){
 let seed=20261203;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},norm=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
 const pc=n=>{let k=0;for(;n;n&=n-1)k++;return k};const masks=Array.from({length:15},(_,i)=>i+1).filter(i=>pc(i)===2||pc(i)===3);
 const scenarios=[{id:"null",terms:{},curve:0},{id:"onePair",terms:{3:.25},curve:0},{id:"pairTriple",terms:{3:.25,13:.25},curve:0},{id:"omittedFourth",terms:{15:.5},curve:0},{id:"curvature",terms:{},curve:.5},{id:"mixed",terms:{3:.25},curve:.5}];
 const R=10000, methods=["naive","split","bonferroni"], results=[];
 const risk=(s,mask=0,beta=0)=>{let err=s.curve*s.curve*8/15;for(let k of [...masks,15])err+=((s.terms[k]||0)-(k===mask?beta:0))**2/3**pc(k);return err};
 const argmax=a=>a.reduce((i,v,j)=>Math.abs(v)>Math.abs(a[i])?j:i,0);
 for(let s of scenarios){let counts=methods.map(()=>({true:0,false:0,reject:0,selectedTrue:0,err:0})),fourth=0,curve=0;
  for(let i=0;i<R;i++){let A=masks.map(k=>(s.terms[k]||0)+norm()/8), B=masks.map(k=>(s.terms[k]||0)+norm()/8),C=A.map((v,j)=>(v+B[j])/2);let p=argmax(C),q=argmax(A);let specs=[[p,C[p],1.96/Math.sqrt(128)],[q,B[q],1.96/8],[p,C[p],2.807033768/Math.sqrt(128)]];
   specs.forEach(([j,v,crit],m)=>{let k=masks[j],trueTerm=!!s.terms[k],hit=Math.abs(v)>crit;counts[m].selectedTrue+=+trueTerm;counts[m].reject+=+hit;counts[m].true+=+(hit&&trueTerm);counts[m].false+=+(hit&&!trueTerm);counts[m].err+=risk(s,hit?k:0,hit?v:0);});
   fourth+=+(Math.abs((s.terms[15]||0)+norm()/8)>1.96/8);
   let se=Math.sqrt(1/16+1/64);curve+=+(Math.abs(s.curve+se*norm())>1.96*se);
  }
  results.push({id:s.id,R,baselineRMSE:Math.sqrt(risk(s)),methods:counts.map((v,i)=>({name:methods[i],selectedTrue:v.selectedTrue/R,confirmedTrue:v.true/R,confirmedFalse:v.false/R,reject:v.reject/R,transferRMSE:Math.sqrt(v.err/R)})),fourthDetect:fourth/R,curvatureDetect:curve/R});
 }
 const corners=Array.from({length:16},(_,i)=>Array.from({length:4},(_,j)=>i&(1<<j)?1:-1));const basis=(x,m)=>x.reduce((v,z,j)=>m&(1<<j)?v*z:v,1);
 for(let m=0;m<16;m++)for(let k=0;k<16;k++){let v=corners.reduce((s,x)=>s+basis(x,m)*basis(x,k),0);if(v!==(m===k?16:0))throw Error("orthogonality")}
 const old=corners.filter(x=>x.filter(v=>v===1).length<=1),h=x=>(x[0]+1)*(x[1]+1);if(old.some(x=>h(x)!==0)||!corners.some(x=>h(x)===4))throw Error("OFAT witness");
 return {masks,results,oldDesignWitness:{oldPoints:old.length,allCorners:corners.length,oldValues:old.map(h),allValues:corners.map(h)},orthogonalityChecks:256,totalReplicates:R*scenarios.length,nominalNaiveNull:1-.95**10};
}
console.log(JSON.stringify(run(),null,2));
