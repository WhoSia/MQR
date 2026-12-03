// Synthetic physical family; not experimental observations.
function run(){
 const a=.25, worlds=[2,4,8].flatMap(K=>[0,4,16].map(l=>({K,l}))), assert=(b,m)=>{if(!b)throw Error(m)};
 const force=(w,q)=>w.K*q+w.l*q**3*(q*q-a*a);
 const energy=(w,q)=>w.K*q*q/2+w.l*(q**6/6-a*a*q**4/4);
 const root=(w,F)=>{let lo=0,hi=F/w.K+1;for(let i=0;i<70;i++){let m=(lo+hi)/2;if(force(w,m)<F)lo=m;else hi=m;}let q=(lo+hi)/2;assert(Math.abs(force(w,q)-F)<1e-11,"root");return q;};
 const tasks=worlds.map(w=>[force(w,.5),force(w,1),root(w,3),energy(w,.8)]);
 const exact=worlds.map((w,i)=>({...w,calibration:force(w,a),slope:w.K,minimumDerivative:w.K-w.l*9*a**4/20,tasks:tasks[i]}));assert(exact.every(w=>w.minimumDerivative>0),"monotonicity");
 let lowerBounds=[];for(let K of [2,4,8]){let i=worlds.findIndex(w=>w.K===K),j=i+2;lowerBounds.push({K,halfDifference:tasks[i].map((v,k)=>Math.abs(v-tasks[j][k])/2)});}
 let seed=20261203;const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296},norm=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
 let results=[];for(let sd of [.02,.1])for(let n of [8,32]){
 let design=[[],[[a,n]],[[a,n/2],[.75,n/2]]],acc=design.map(()=>({sq:[0,0,0,0],k:0,l:0,joint:0}));
 const R=500;
 for(let i=0;i<worlds.length;i++)for(let rep=0;rep<R;rep++){let noise1=norm(),noise2=norm();for(let d=0;d<design.length;d++){let obs=design[d].map(([q,m],j)=>({q,m,y:force(worlds[i],q)+sd*(j===0?noise1:noise2)/Math.sqrt(m)})),log=worlds.map(w=>-obs.reduce((s,o)=>s+o.m*(o.y-force(w,o.q))**2/(2*sd*sd),0)),max=Math.max(...log),p=log.map(v=>Math.exp(v-max)),sum=p.reduce((s,v)=>s+v,0);p=p.map(v=>v/sum);
 let pred=Array.from({length:4},(_,k)=>p.reduce((s,v,j)=>s+v*tasks[j][k],0));
 for(let k=0;k<4;k++)acc[d].sq[k]+=(pred[k]-tasks[i][k])**2;
 let kp=[0,0,0],lp=[0,0,0];p.forEach((v,j)=>{kp[Math.floor(j/3)]+=v;lp[j%3]+=v;});const arg=x=>x.indexOf(Math.max(...x));acc[d].k+=+(arg(kp)===Math.floor(i/3));acc[d].l+=+(arg(lp)===i%3);acc[d].joint+=+(arg(p)===i);
 }}
 results.push({sd,n,designs:acc.map((x,d)=>({d,rmse:x.sq.map(v=>Math.sqrt(v/(R*9))),Kaccuracy:x.k/(R*9),lambdaAccuracy:x.l/(R*9),jointAccuracy:x.joint/(R*9)}))});
 }
 return {exact,lowerBounds,results,replicatesPerCell:4500,totalWorldReplicates:18000,totalPosteriorFits:54000};
}
console.log(JSON.stringify(run(),null,2));
