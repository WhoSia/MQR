// MQR 5.8, deterministic affine bridge witness. Node.js, no dependencies.
function affineBridgeExperiment(){
  const tau=2*Math.PI;
  let seed=20261207;
  const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const v=(x,y)=>[x,y], add=(a,b)=>v(a[0]+b[0],a[1]+b[1]), sub=(a,b)=>v(a[0]-b[0],a[1]-b[1]), scale=(a,k)=>v(a[0]*k,a[1]*k);
  const norm=a=>Math.hypot(...a), dot=(a,b)=>a[0]*b[0]+a[1]*b[1], det=A=>A[0]*A[3]-A[1]*A[2], apply=(A,x)=>v(A[0]*x[0]+A[1]*x[1],A[2]*x[0]+A[3]*x[1]), inv=A=>[A[3]/det(A),-A[1]/det(A),-A[2]/det(A),A[0]/det(A)], mm=(A,B)=>[A[0]*B[0]+A[1]*B[2],A[0]*B[1]+A[1]*B[3],A[2]*B[0]+A[3]*B[2],A[2]*B[1]+A[3]*B[3]], tr=A=>[A[0],A[2],A[1],A[3]];
  const rot=t=>[Math.cos(t),-Math.sin(t),Math.sin(t),Math.cos(t)], wrap=t=>Math.atan2(Math.sin(t),Math.cos(t));
  const assert=(c,m)=>{if(!c)throw Error(m);};
  const angle=x=>Math.atan2(x[1],x[0]);
  function sample(rho,phi,bad=false) {
    const C=scale(v(Math.cos(phi),Math.sin(phi)),rho);
    const A=mm(mm(rot(tau*rnd()),[.6+2*rnd(),0,0,(rnd()<.5?-1:1)*(.6+2*rnd())]),rot(tau*rnd()));
    const o=v(8*rnd()-4,8*rnd()-4), period=.5+10*rnd(), epoch=30*rnd()-15, phase=tau*rnd();
    const T=E=>(E-C[0]*Math.sin(E)+C[1]*Math.cos(E)+(bad?.12*Math.sin(2*E):0))/tau;
    const points=Array.from({length:33},(_,i)=>{const E=phase+tau*i/32;return {p:add(o,apply(A,v(Math.cos(E),Math.sin(E)))),t:epoch+period*(T(E)-T(phase))};});
    return {observation:{o,S:mm(A,tr(A)),period,points},truth:{A,o,C,phase}};
  }
  function infer({o,S,period,points}){
    const x=Math.sqrt(S[0]), y=S[2]/x, z=Math.sqrt(S[3]-y*y);
    let W=[x,0,y,z];
    let angles=points.map(p=>angle(apply(inv(W),sub(p.p,o))));
    if(wrap(angles[1]-angles[0])<0){W=[x,0,y,-z];angles=points.map(p=>angle(apply(inv(W),sub(p.p,o))));}
    const un=[angles[0]];for(let j=1;j<angles.length;j++)un.push(un[j-1]+wrap(angles[j]-angles[j-1]));
    const E0=un[0],t0=points[0].t;
    const rows=un.map((E,i)=>({a:Math.sin(E0)-Math.sin(E),b:Math.cos(E)-Math.cos(E0),d:tau*(points[i].t-t0)/period-(E-E0)}));
    let aa=0,ab=0,bb=0,ad=0,bd=0;
    for(const {a,b,d} of rows){aa+=a*a;ab+=a*b;bb+=b*b;ad+=a*d;bd+=b*d;}
    const den=aa*bb-ab*ab;
    const c=v((bb*ad-ab*bd)/den,(aa*bd-ab*ad)/den);
    const residual=Math.sqrt(rows.reduce((s,{a,b,d})=>s+(a*c[0]+b*c[1]-d)**2,0)/rows.length)/tau;
    return {W,c,rho:norm(c),native:add(o,apply(W,c)),o,residual};
  }
  function bridge(a,b){
    if(a.residual>1e-9||b.residual>1e-9||Math.abs(a.rho-b.rho)>1e-9)return {status:"rejected"};
    if(a.rho<1e-9)return {status:"nonunique"};
    const Q=rot(angle(b.c)-angle(a.c)), L=mm(mm(b.W,Q),inv(a.W));
    return {status:"identified",L,d:sub(b.o,apply(L,a.o))};
  }
  const result={seed:20261207,sameNonzero:0,centered:0,differentRho:0,nonAreal:0,maxCenterError:0,maxRhoError:0,maxBridgeError:0,maxTimingResidual:0,metricCases:0,metricAdmissible:0,metricRejected:0,metricWitnesses:0,maxInverseSquareResidual:0,minAlternativeInverseSquareSpread:Infinity};
  for(let i=0;i<400;i++){
    const rho=.03+.9*rnd(),phi=tau*rnd();
    const a=sample(rho,phi),b=sample(rho,phi),ia=infer(a.observation),ib=infer(b.observation),br=bridge(ia,ib);
    assert(br.status==="identified","same rho rejected");
    const ce=norm(sub(ia.native,add(a.truth.o,apply(a.truth.A,a.truth.C))));
    result.maxCenterError=Math.max(result.maxCenterError,ce,norm(sub(ib.native,add(b.truth.o,apply(b.truth.A,b.truth.C)))));
    result.maxRhoError=Math.max(result.maxRhoError,Math.abs(rho-ia.rho),Math.abs(rho-ib.rho));
    result.maxTimingResidual=Math.max(result.maxTimingResidual,ia.residual,ib.residual);
    // hidden map is used only for held-out evaluation, never in infer or bridge.
    const truthL=mm(b.truth.A,inv(a.truth.A)), truthD=sub(b.truth.o,apply(truthL,a.truth.o));
    for(let j=0;j<5;j++){const E=tau*rnd(),p=add(a.truth.o,apply(a.truth.A,v(Math.cos(E),Math.sin(E))));
      result.maxBridgeError=Math.max(result.maxBridgeError,norm(sub(add(apply(br.L,p),br.d),add(apply(truthL,p),truthD))));}
    result.sameNonzero++;
    assert(bridge(infer(sample(0,phi).observation),infer(sample(0,phi).observation)).status==="nonunique","zero center identified");result.centered++;
    assert(bridge(ia,infer(sample(rho/2,phi).observation)).status==="rejected","different rho accepted");result.differentRho++;
    assert(bridge(ia,infer(sample(rho,phi,true).observation)).status==="rejected","nonareal accepted");result.nonAreal++;
  }
  for(let i=0;i<100;i++){
    const r=.05+.9*rnd();
    for(const q of [1-r,1-r/2,1,1+r/2,1+r,1-r-.025,1+r+.025,1-r*r]){
      // metric diag(1,q). Force magnitude (coefficient n^2/D^3) is
      // radial iff R^2 is injective as a function of cos E.
      assert(q>0,"invalid metric");
      const R2=z=>(z-r)**2+q*(1-z*z), D=z=>1-r*z;
      const allowed=Math.abs(1-q)<=r+1e-13;
      let monotone=true,prev=R2(-1);
      for(let k=1;k<=1000;k++){const z=-1+2*k/1000,x=R2(z);if(x>prev+1e-12)monotone=false;prev=x;}
      assert(allowed===monotone,"metric classification mismatch");
      result.metricCases++;
      if(allowed){result.metricAdmissible++;}else{
        result.metricRejected++;
        const z0=r/(1-q),d=.4*(1-Math.abs(z0)),l=z0-d,h=z0+d;
        assert(d>0&&Math.abs(R2(l)-R2(h))<1e-12&&Math.abs(D(l)-D(h))>1e-8,"missing equal-radius witness");
        result.metricWitnesses++;
      }
      const ratios=Array.from({length:51},(_,k)=>R2(-1+2*k/50)/D(-1+2*k/50)**2);
      const spread=Math.max(...ratios)-Math.min(...ratios);
      if(Math.abs(q-(1-r*r))<1e-13)result.maxInverseSquareResidual=Math.max(result.maxInverseSquareResidual,spread);
      else if(Math.abs(q-1)<1e-13)result.minAlternativeInverseSquareSpread=Math.min(result.minAlternativeInverseSquareSpread,spread);
    }
  }
  // Off-diagonal SPD metric violates reflection condition around recovered center.
  const r=.6,G=[1,.2,.2,1],R2=E=>{const w=v(Math.cos(E)-r,Math.sin(E));return dot(w,apply(G,w));};
  result.offDiagonalReflectionGap=Math.abs(R2(.7)-R2(-.7));
  assert(result.offDiagonalReflectionGap>1e-3,"off-diagonal witness failed");
  assert(result.maxCenterError<1e-9&&result.maxRhoError<1e-9&&result.maxBridgeError<1e-8&&result.maxInverseSquareResidual<1e-9,"accuracy gate");
  return result;
}
console.log(JSON.stringify(affineBridgeExperiment(),null,2));
