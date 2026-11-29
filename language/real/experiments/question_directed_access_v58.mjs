// Deterministic finite research abstraction, not a general scientific agent. Infinity serialized as INFEASIBLE.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};const pop=x=>{let n=0;while(x){x&=x-1;n++}return n};const bits=(s,n)=>Array.from({length:n},(_,i)=>i).filter(i=>s&(1<<i));const INF=Infinity;
 function engine(p){const n=p.n,full=(1<<n)-1,prior=p.prior||Array(n).fill(1/n),mass=s=>bits(s,n).reduce((a,i)=>a+prior[i],0),done=s=>p.regions.some(r=>(s&r)===s);
 function choices(s,k){let out=[];for(const a of p.actions){if((k&a.req)!==a.req)continue;let kk=k|a.grant,groups={};for(const i of bits(s,n)){let o=a.out[i];groups[o]=(groups[o]||0)|(1<<i);}let g=Object.values(groups);if(kk===k&&g.length===1)continue;out.push({a,kk,g});}return out;}
 const memo=new Map();function solve(s,k,mode){if(done(s))return {value:0,action:null};let key=[s,k,mode].join("/");if(memo.has(key))return memo.get(key);let best={value:INF,action:null};for(const q of choices(s,k)){let children=q.g.map(t=>solve(t,q.kk,mode).value);let value=q.a.cost+(mode==="worst"?Math.max(...children):children.reduce((a,v,i)=>a+v*mass(q.g[i])/mass(s),0));if(value<best.value-1e-10)best={value,action:q.a.id};}memo.set(key,best);return best;}
 function greedy(s,k){if(done(s))return null;let qs=choices(s,k);let ranked=qs.filter(q=>q.g.length>1).map(q=>({id:q.a.id,score:-q.g.reduce((a,g)=>{let f=mass(g)/mass(s);return a+f*Math.log2(f)},0)/q.a.cost})).sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id));return ranked[0]?.id||qs.filter(q=>q.kk!==k).sort((a,b)=>a.a.cost-b.a.cost||a.a.id.localeCompare(b.a.id))[0]?.a.id||null;}
 function replay(mode){let paths=[];for(let i=0;i<n;i++){let s=full,k=0,cost=0,path=[];while(!done(s)){let id=mode==="greedy"?greedy(s,k):solve(s,k,mode).action;if(!id){cost=INF;break;}let q=choices(s,k).find(q=>q.a.id===id);assert(q,"unavailable");let next=q.g.find(g=>g&(1<<i));assert(next&&(next!==s||q.kk!==k),"no progress");s=next;k=q.kk;cost+=q.a.cost;path.push(id);assert(path.length<=n+p.actions.length,"cycle");}paths.push({world:i,cost,success:done(s),remaining:bits(s,n),path});}return {expected:paths.reduce((a,z,i)=>a+prior[i]*z.cost,0),worst:Math.max(...paths.map(z=>z.cost)),paths};}
 function brute(ids,k,mode){if(p.regions.some(r=>ids.every(i=>r&(1<<i))))return 0;let v=INF;for(let a of p.actions){if((a.req&k)!==a.req)continue;let groups=[];for(let i of ids){let g=groups.find(g=>a.out[g[0]]===a.out[i]);if(g)g.push(i);else groups.push([i]);}let kk=k|a.grant;if(groups.length===1&&kk===k)continue;let z=groups.map(g=>brute(g,kk,mode));let cost=a.cost+(mode==="worst"?Math.max(...z):z.reduce((t,c,j)=>t+c*groups[j].reduce((a,i)=>a+prior[i],0)/ids.reduce((a,i)=>a+prior[i],0),0));v=Math.min(v,cost);}return v;}
 function minimalBlockers(){let out=[];for(let s=1;s<=full;s++){if(done(s))continue;if(bits(s,n).every(i=>done(s^(1<<i))))out.push(bits(s,n));}return out;}
 const e=replay("expected"),w=replay("worst"),g=replay("greedy");const eq=(a,b)=>a===b||Math.abs(a-b)<1e-9;assert(eq(e.expected,solve(full,0,"expected").value),"expected replay mismatch");assert(eq(w.worst,solve(full,0,"worst").value),"worst replay mismatch");if(p.check){assert(eq(e.expected,brute(bits(full,n),0,"expected")),"brute expected");assert(eq(w.worst,brute(bits(full,n),0,"worst")),"brute worst");}
 return {expected:e,worst:w,greedy:g,blockers:minimalBlockers(),states:memo.size};
 }
 const t=(id,out,cost=1,req=0,grant=0)=>({id,out,cost,req,grant});
 const examples=[
 {id:"overlap-triple",n:3,regions:[3,5,6],actions:[t("binary",[0,0,1])],check:true},
 {id:"overlap-pairwise-insufficient",n:3,regions:[3,5,6],actions:[],check:true},
 {id:"calibration-sign",n:3,regions:[1,6],actions:[t("existing-covariance",[0,0,0]),t("acquire-independent-calibration",[0,0,0],2,0,1),t("calibrated-sign-threshold",[1,0,0],1,1)],check:true},
 {id:"polynomial-support",n:2,regions:[1,2],actions:[t("old-grid",[0,0]),t("extend-support",[0,0],2,0,1),t("new-site",[0,1],1,1)],check:true},
 {id:"conditional-acquisition",n:4,regions:[7,8],actions:[t("ordinary",[0,0,1,1]),t("acquire",[0,0,0,0],2,0,1),t("fine",[0,0,0,1],1,1)],check:true},
 {id:"unreachable",n:2,regions:[1,2],actions:[t("baseline",[0,0])],check:true}
 ];
 let state=20261129;const rnd=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return(state+.5)/4294967296;};let random=[];for(let j=0;j<100;j++){let p={n:8,regions:[15,240],actions:[...Array.from({length:3},(_,i)=>t("ordinary"+i,Array.from({length:8},()=>+(rnd()>.5)))),t("acquire",Array(8).fill(0),1+Math.floor(rnd()*3),0,1),t("target",[0,0,0,0,1,1,1,1],1,1)]};let r=engine(p);random.push({id:j,actions:p.actions,expected:r.expected.expected,worst:r.worst.worst,greedy:r.greedy.expected,greedyWorst:r.greedy.worst,states:r.states});}
 const cases=examples.map(p=>({id:p.id,...engine(p)}));
 const summary={trials:random.length,optimalMean:random.reduce((s,r)=>s+r.expected,0)/100,greedyMean:random.reduce((s,r)=>s+r.greedy,0)/100,strictlyBetter:random.filter(r=>r.greedy>r.expected+1e-9).length,equal:random.filter(r=>Math.abs(r.greedy-r.expected)<1e-9).length,meanWorstOptimal:random.reduce((s,r)=>s+r.worst,0)/100,meanWorstGreedy:random.reduce((s,r)=>s+r.greedyWorst,0)/100,verifiedWorldReplays:100*8*3+examples.reduce((s,p)=>s+p.n*3,0)};
 return {cases,summary,random};
}
console.log(JSON.stringify(run(),(k,v)=>v===Infinity?'INFEASIBLE':v,2));
