// Fixed five-point symmetric design; historical Pontius replay (transcription).
function run(csv){
 const dot=(a,b,w)=>a.reduce((s,v,i)=>s+v*b[i]*w[i],0);
 function orth(x,w,d){const basis=[];const info=[];for(let k=0;k<=d;k++){let v=x.map(z=>z**k);for(const q of basis){const p=dot(v,q,w);v=v.map((z,i)=>z-p*q[i]);}const s=dot(v,v,w);info.push(s);if(s<1e-12)break;basis.push(v.map(z=>z/Math.sqrt(s)));}while(info.length<d+1)info.push(0);return info;}
 const designs=[];for(let a=0;a<=18;a++)for(let b=0;b<=18-a;b++){const c=36-2*a-2*b,w=[a,b,c,b,a].map(z=>z/36),i=orth([-1,-.5,0,.5,1],w,4).slice(1);designs.push({counts:[a,b,c,b,a],i});}
 const max=[0,1,2,3].map(k=>Math.max(...designs.map(d=>d.i[k])));for(const d of designs){d.e=d.i.map((v,k)=>v/max[k]);d.min=Math.min(...d.e);}
 const front=designs.filter(d=>!designs.some(q=>q.e.every((v,i)=>v>=d.e[i]-1e-10)&&q.e.some((v,i)=>v>d.e[i]+1e-10)));
 const best=designs.slice().sort((a,b)=>b.min-a.min)[0];
 const picks={endpoint:designs.find(d=>d.counts.join()==="18,0,0,0,18"),quadraticT:designs.find(d=>d.counts.join()==="9,0,18,0,9"),balanced:best,nearUniform:designs.find(d=>d.counts.join()==="7,7,8,7,7")};
 if(Math.abs(max[1]-.25)>1e-12||Math.abs(picks.endpoint.i[1])>1e-12||picks.quadraticT.i[3]!==0)throw Error("alias failure");
 const d=csv.trim().split("\n").slice(1).map(l=>{const [y,x]=l.split(",").map(Number);return {y,x:(x-1575000)/1425000};});if(d.length!==40)throw Error("input");
 function fit(rows,k){let A=Array.from({length:k+1},(_,i)=>Array.from({length:k+2},(_,j)=>rows.reduce((s,r)=>s+r.x**i*(j===k+1?r.y:r.x**j),0)));for(let i=0;i<=k;i++){let p=i;for(let j=i+1;j<=k;j++)if(Math.abs(A[j][i])>Math.abs(A[p][i]))p=j;[A[i],A[p]]=[A[p],A[i]];let z=A[i][i];if(Math.abs(z)<1e-12)throw Error("singular");A[i]=A[i].map(v=>v/z);for(let j=0;j<=k;j++)if(j!==i){z=A[j][i];A[j]=A[j].map((v,l)=>v-z*A[i][l]);}}return A.map(r=>r[k+1]);}
 const pred=(x,b)=>b.reduceRight((s,v)=>s*x+v,0);
 const replay=[];for(const [name,idx] of Object.entries({edge:[0,1,2,17,18,19],three:[0,1,9,10,18,19],space:[0,4,8,11,15,19]}))for(const block of [0,1]){const train=idx.map(i=>d[block*20+i]),test=d.slice((1-block)*20,(2-block)*20),models=[];for(let k=1;k<=4;k++){const b=fit(train,k),rss=train.reduce((s,r)=>s+(r.y-pred(r.x,b))**2,0),rmse=Math.sqrt(test.reduce((s,r)=>s+(r.y-pred(r.x,b))**2,0)/20);models.push({k,bic:6*Math.log(rss/6)+(k+1)*Math.log(6),rmse});}const selected=models.slice().sort((a,b)=>a.bic-b.bic)[0];replay.push({name,block,models,selected});}
 return {count:designs.length,frontCount:front.length,max,picks,front,replay};
}
const csv="y,x,source_row\n0.11019,150000,1\n0.21956,300000,2\n0.32949,450000,3\n0.43899,600000,4\n0.54803,750000,5\n0.65694,900000,6\n0.76562,1050000,7\n0.87487,1200000,8\n0.98292,1350000,9\n1.09146,1500000,10\n1.20001,1650000,11\n1.30822,1800000,12\n1.41599,1950000,13\n1.52399,2100000,14\n1.63194,2250000,15\n1.73947,2400000,16\n1.84646,2550000,17\n1.95392,2700000,18\n2.06128,2850000,19\n2.16844,3000000,20\n0.11052,150000,21\n0.22018,300000,22\n0.32939,450000,23\n0.43886,600000,24\n0.54798,750000,25\n0.65739,900000,26\n0.76596,1050000,27\n0.87474,1200000,28\n0.98300,1350000,29\n1.09150,1500000,30\n1.20004,1650000,31\n1.30818,1800000,32\n1.41613,1950000,33\n1.52408,2100000,34\n1.63159,2250000,35\n1.73965,2400000,36\n1.84696,2550000,37\n1.95445,2700000,38\n2.06177,2850000,39\n2.16829,3000000,40\n";
console.log(JSON.stringify(run(csv),null,2));
