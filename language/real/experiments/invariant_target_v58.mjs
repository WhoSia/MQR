// MQR 5.8 exact population invariance with target and representation changes.
function run(){
 const masks=Array.from({length:8},(_,i)=>i), envs=[[0,0,0],[1,0,0],[0,1,0],[0,0,1]], scenarios=[{name:"physical",b:[1,1,0],offset:[0,0,0,0]},{name:"different_measurement",b:[0,1,1],offset:[0,0,0,0]},{name:"target_shift",b:[1,1,0],offset:[0,0,0,0,1],extra:true}];
 const rows=[];
 for(const s of scenarios){
  const es=s.extra?[...envs,[0,0,0]]:envs;
  for(let k=1;k<=es.length;k++){
   const accepted=masks.filter(m=>{
    const intercepts=es.slice(0,k).map((mu,e)=>s.offset[e]+s.b.reduce((a,b,j)=>a+((m>>j&1)?0:b*mu[j]),0));
    return intercepts.every(a=>Math.abs(a-intercepts[0])<1e-12)
   });
   const intersection=accepted.length?accepted.reduce((a,b)=>a&b,7):null;
   rows.push({scenario:s.name,environments:k,accepted,intersection});
  }
 }
 const assert=(c,m)=>{if(!c)throw Error(m)};
 assert(rows.find(r=>r.scenario==="physical"&&r.environments===4).intersection===3,"physical");
 assert(rows.find(r=>r.scenario==="different_measurement"&&r.environments===4).intersection===6,"measurement");
 assert(rows.find(r=>r.scenario==="target_shift"&&r.environments===5).intersection===null,"empty family");
 // A common linear re-expression of two independent observed coordinates can alter supports while preserving the full data sigma algebra.
 // Y=X1+X2+eps, U=X1+X2, V=X1-X2, W=X3. Var U=Var V=2, Cov UV=0.
 const transformed=[];
 for(let k=1;k<=4;k++){
  const a=masks.filter(m=>envs.slice(0,k).every(mu=>(m&1)||mu[0]+mu[1]===0));
  transformed.push({environments:k,accepted:a,intersection:a.reduce((a,b)=>a&b,7)});
 }
 assert(transformed[3].intersection===1,"representation");
 return {rows,transformed,scope:"exact population Gaussian conditional means; independent coordinates and common covariance, no fitted data"};
}
console.log(JSON.stringify(run(),null,2));
