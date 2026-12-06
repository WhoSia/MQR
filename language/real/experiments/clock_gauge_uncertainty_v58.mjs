// MQR 5.8: clock confounding and exact-noise confidence disks. Run with Node.js.
function experiment(){
  let seed=491207;const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const gauss=()=>Math.sqrt(-2*Math.log(Math.max(rand(),1e-15)))*Math.cos(2*Math.PI*rand());
  const tau=2*Math.PI, hypot=Math.hypot, clip=(x,a,b)=>Math.max(a,Math.min(b,x)), wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
  const assert=(x,m)=>{if(!x)throw Error(m)};
  const t=(E,u,v)=>(E-u*Math.sin(E)+v*(Math.cos(E)-1))/tau;
  function invert(s,u,v){let lo=tau*s-3,hi=tau*s+3;for(let k=0;k<70;k++){const m=(lo+hi)/2;if(t(m,u,v)<s)lo=m;else hi=m;}return (lo+hi)/2;}
  let warpError=0,minRate=Infinity,maxRate=0;
  for(let i=0;i<100;i++){
    const a=.85*rand(),b=.85*rand(),p=tau*rand(),q=tau*rand(),u=a*Math.cos(p),v=a*Math.sin(p),x=b*Math.cos(q),y=b*Math.sin(q);
    for(let j=0;j<=120;j++){const E=tau*j/120, e=invert(t(E,u,v),u,v),s=t(e,x,y),rate=(1-x*Math.cos(E)-y*Math.sin(E))/(1-u*Math.cos(E)-v*Math.sin(E));warpError=Math.max(warpError,Math.abs(s-t(E,x,y)));minRate=Math.min(minRate,rate);maxRate=Math.max(maxRate,rate);}
  }
  function fit(rho,phi,N,noise,extra=0){
    const u=rho*Math.cos(phi),v=rho*Math.sin(phi),start=tau*rand(),epoch=rand()*30;
    let U=0,V=0,H=0,J=0;
    for(let i=0;i<N;i++){let E=start+tau*i/N, y=tau*(epoch+t(E,u,v)+noise*gauss()+extra*Math.sin(2*E))-E;
      U-=2*y*Math.sin(E)/N;V+=2*y*Math.cos(E)/N;H+=2*y*Math.sin(2*E)/N;J+=2*y*Math.cos(2*E)/N;}
    const sd=tau*noise*Math.sqrt(2/N), radius=sd*Math.sqrt(-2*Math.log(.05)), pairRadius=sd*Math.sqrt(-2*Math.log(.025));
    const r=hypot(U,V),a=Math.atan2(V,U);
    return {r,a,U,V,radius,pairRadius,cover:hypot(U-u,V-v)<=radius,resolved:r>radius,err:Math.abs(wrap(a-phi)),second:hypot(H,J)>radius};
  }
  const rows=[],reps=3000;
  for(const N of [16,64])for(const noise of [.01,.03])for(const rho of [0,.02,.1,.6]){
    let cover=0,resolved=0,errSum=0,angleCover=0,angleN=0,falseReject=0,power=0,secondNull=0,secondAlt=0;
    for(let k=0;k<reps;k++){
      let p=tau*rand(),q=tau*rand(),a=fit(rho,p,N,noise),b=fit(rho,q,N,noise),c=fit(rho+.1,q,N,noise),d=fit(rho,p,N,noise,.01);
      cover+=a.cover;resolved+=a.resolved;secondNull+=a.second;secondAlt+=d.second;
      if(rho>0&&a.resolved){angleN++;errSum+=a.err;angleCover+=a.err<=Math.asin(clip(a.radius/a.r,0,1));}
      falseReject+=Math.abs(a.r-b.r)>a.pairRadius+b.pairRadius;power+=Math.abs(a.r-c.r)>a.pairRadius+c.pairRadius;
    }
    rows.push({N,noise,rho,reps,coverage:cover/reps,resolved:resolved/reps,conditionalAngleMeanDeg:angleN?errSum/angleN*180/Math.PI:null,conditionalAngleCoverage:angleN?angleCover/angleN:null,pairFalseReject:falseReject/reps,pairPowerDeltaPoint1:power/reps,secondHarmonicFalseReject:secondNull/reps,secondHarmonicPower:secondAlt/reps});
  }
  // A periodic clock error passes rational recurrence constraints exactly and nearly passes nearby irrational ratios over finite windows.
  const g=s=>s+.03*Math.sin(tau*s);
  let rationalResidual=0,nearResidual=0;
  for(let i=0;i<2000;i++){const s=i/71;rationalResidual=Math.max(rationalResidual,Math.abs(g(s+2)-g(s)-2),Math.abs(g(s+3)-g(s)-3));nearResidual=Math.max(nearResidual,Math.abs(g(s+2+Math.sqrt(2)*1e-5)-g(s)-(2+Math.sqrt(2)*1e-5)));}
  assert(warpError<1e-12&&minRate>0&&rationalResidual<1e-12,"exact witness");
  return {seed:491207,warp:{pairs:100,pointsPerPair:121,maxError:warpError,minRate,maxRate},recurrence:{rationalResidual,nearResidual,clockErrorAmplitude:.03},rows};
}
console.log(JSON.stringify(experiment(),null,2));
