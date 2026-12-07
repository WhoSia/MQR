function run(){
const out={matrices:0,closure:0,mismatch:0,maxCorrectedError:0,spin:[]};
for(let n=1;n<=3;n++)for(let m=1;m<=3;m++){
const count=3**(m*n);
for(let id=0;id<count;id++){
let k=id,A=Array.from({length:m},()=>Array.from({length:n},()=>{let v=k%3-1;k=Math.floor(k/3);return v}));
let s=Array.from({length:n},(_,j)=>A.reduce((a,r)=>a+r[j],0));out.matrices++;
if(s.every(x=>x===s[0])){out.closure++;let a=s[0];for(let t=0;t<2**n;t++){let w=Array.from({length:n},(_,j)=>(t>>j&1)?1:-1),avg=w.reduce((a,b)=>a+b,0)/n,z=w.reduce((q,x,j)=>q+x*s[j],0)/m;out.maxCorrectedError=Math.max(out.maxCorrectedError,Math.abs(z-n*a/m*avg));if(Math.abs(z-a/m*avg)>1e-12)out.mismatch++;}}
}}
for(let K of [0,.1,.5,1,2,3]){
let states=[];for(let a of [-1,1])for(let b of [-1,1])for(let c of [-1,1])states.push({a,b,c,w:Math.exp(K*b*(a+c))});
let Z=states.reduce((s,r)=>s+r.w,0),p=[],q=[],plus=[],minus=[];
let eff=.5*Math.log(Math.cosh(2*K)),norm=4*Math.cosh(eff);
for(let a of [-1,1])for(let c of [-1,1]){p.push(states.filter(r=>r.a===a&&r.c===c).reduce((s,r)=>s+r.w,0)/Z);q.push(Math.exp(eff*a*c)/norm);plus.push(Math.exp(K*(a+c))/(4*Math.cosh(K)**2));minus.push(Math.exp(-K*(a+c))/(4*Math.cosh(K)**2));}
let TV=(p,q)=>p.reduce((s,v,i)=>s+Math.abs(v-q[i]),0)/2;
let err=TV(p,q),clamp=TV(plus,minus);if(err>1e-12||Math.abs(clamp-Math.tanh(K))>1e-12)throw Error("identity");
out.spin.push({K,eff,marginalTV:err,clampTV:clamp,plus,minus,p});
}
if(out.maxCorrectedError>1e-12)throw Error("linear identity");
return out;
}
console.log(JSON.stringify(run(),null,2));
