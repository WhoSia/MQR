function audit(){
 let seed=20261130;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296};const r=n=>Math.floor(rand()*n);
 function test(p){let full=(1<<p.n)-1;const solved=s=>p.regions.some(g=>(g&s)===s);const groups=(s,a)=>{let m=[0,0];for(let i=0;i<p.n;i++)if(s&(1<<i))m[a.out[i]]|=1<<i;return m.filter(Boolean);};let k=0;while(true){let old=k;for(let a of p.actions)if((k&a.req)===a.req)k|=a.grant;if(k===old)break;}let cells=[full];for(let a of p.actions)if((k&a.req)===a.req)cells=cells.flatMap(s=>groups(s,a));const closure=cells.every(solved);let memo=new Map();function feasible(s,b){if(solved(s))return true;let key=s+","+b;if(memo.has(key))return memo.get(key);let yes=false;for(let a of p.actions){if((b&a.req)!==a.req)continue;let g=groups(s,a),bb=b|a.grant;if(g.length===1&&bb===b)continue;if(g.every(t=>feasible(t,bb))){yes=true;break;}}memo.set(key,yes);return yes;}let recursive=feasible(full,0);if(closure!==recursive)throw Error("closure criterion mismatch");return {closure,recursive,cells:cells.length,k,obstruction:cells.filter(s=>!solved(s))};}
 let fixed=[
 {n:3,regions:[3,5,6],actions:[]},
 {n:2,regions:[1,2],actions:[{req:1,grant:2,out:[0,0]},{req:2,grant:1,out:[0,0]},{req:3,grant:0,out:[0,1]}]},
 {n:2,regions:[1,2],actions:[{req:0,grant:1,out:[0,0]},{req:1,grant:2,out:[0,0]},{req:3,grant:0,out:[0,1]}]}];
 let summary={N:500,possible:0,impossible:0,unlockedAll:0};for(let j=0;j<500;j++){let n=3+r(4),regions=Array.from({length:2+r(3)},()=>1+r((1<<n)-1));for(let i=0;i<n;i++)if(!regions.some(s=>s&(1<<i)))regions.push(1<<i);let actions=Array.from({length:3+r(5)},()=>({req:r(4),grant:r(4),out:Array.from({length:n},()=>r(2))}));let z=test({n,regions,actions});summary.possible+=+z.closure;summary.impossible+=+!z.closure;summary.unlockedAll+=+(z.k===3);}return {fixed:fixed.map(test),summary};
}
console.log(JSON.stringify(audit(),null,2));
