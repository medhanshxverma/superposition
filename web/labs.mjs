import {representative as ref,path,step,rotate,pop,prepare,precision,entropy,measure,random} from './engine.mjs';
import {sphere,plot,table} from './plots.mjs';
const $=id=>document.getElementById(id),fmt=(v,n=4)=>Number(v).toFixed(n), pct=v=>fmt(100*v,2)+"%",vec=r=>r.map(x=>fmt(x,3)).join(", ");
const cache=new Map();
async function data(file){if(!cache.has(file)){const res=await fetch(file);if(!res.ok)throw Error("Evidence unavailable: "+file);cache.set(file,file.endsWith(".json")?await res.json():await res.text())}return cache.get(file)}
const safe=s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const slider=(key,label,min,max,inc,val)=>({key,label,min,max,inc,val});
const options=(key,label,values,val=values[0])=>({key,label,values,val});
const n=slider("n","Evolution steps",0,40,1,2),g=slider("g","Dephasing γ",0,1,.01,0),o=slider("o","Coupling Ω",0,3.2,.000001,ref.o),d=slider("d","Detuning Δ",-2,2,.01,0),p=slider("p","Damping p",0,1,.000001,ref.p),t=slider("t","Step Δt",0,3,.05,1),angle=slider("theta","Polar angle",0,3.14159,.01,0),phi=slider("phi","Relative phase",-3.14159,3.14159,.01,0),length=slider("r","Bloch length",0,1,.01,1),eta=slider("eta","Strength η",0,1,.01,.65),seed=slider("seed","Random seed",1,9999,1,731),shots=slider("shots","Shots / basis",1,1000,1,128);
const group=(s)=>'<div class="plot">'+s+'</div>';
const density=r=>'[['+fmt(pop(r))+', '+fmt(r[0]/2)+' '+(r[1]>0?'−':'+')+' '+fmt(Math.abs(r[1]/2))+'i], ['+fmt(r[0]/2)+' '+(r[1]<0?'−':'+')+' '+fmt(Math.abs(r[1]/2))+'i, '+fmt(1-pop(r))+']]';
const stats=r=>table(["Observable","Value"],[["P(Bull)",pct(pop(r))],["Bloch vector",vec(r)],["Density matrix ρ",density(r)],["Purity · Tr(ρ²)",fmt(precision(r))],["Entropy · bits",fmt(entropy(r))],["Eigenvalues",vec([(1+Math.hypot(...r))/2,(1-Math.hypot(...r))/2])]]);
const classPath=k=>path({...ref,g:1},k);
const common={...ref};
const config=v=>({...common,...v,reverse:v.reverse==="Reverse"});
const savedKey="superposition-notebook-v1";
function records(){try{return JSON.parse(localStorage.getItem(savedKey)||"[]")}catch{return []}}
function download(name,contents,mime="text/plain"){const a=document.createElement('a'),u=URL.createObjectURL(new Blob([contents],{type:mime}));a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)}
let cleanup=()=>{};
function mount(id,defs,render){
  const control=$("controls"),display=$("display");let values={},latest="",timer=null;
  const params=new URLSearchParams(location.hash.split("?")[1]||"");
  for(const def of defs){
    const label=document.createElement("label"),title=document.createElement("span");title.textContent=def.label;label.append(title);
    const input=document.createElement(def.values?"select":"input");input.id="control-"+def.key;
    if(def.values){for(const value of def.values)input.add(new Option(value,value));input.value=def.values.includes(params.get(def.key))?params.get(def.key):def.val;values[def.key]=input.value}
    else if(def.text){input.type="text";input.maxLength=160;input.value=(params.get(def.key)??def.val).slice(0,160);values[def.key]=input.value}
    else{input.type="range";input.min=def.min;input.max=def.max;input.step=def.inc;const raw=params.has(def.key)?Number(params.get(def.key)):def.val;input.value=Number.isFinite(raw)?raw:def.val;values[def.key]=+input.value}
    label.append(input);const out=document.createElement("output");
    if(input.type==="range"){out.value=fmt(+input.value,def.inc===1?0:3);label.append(out)}
    input.oninput=()=>{values[def.key]=input.type==="range"?+input.value:input.value;out.value=fmt(+input.value,def.inc===1?0:3);draw()};control.append(label)
  }
  function action(name,fn){const b=document.createElement("button");b.textContent=name;b.onclick=fn;control.append(b);return b}
  function update(key,value){const el=$("control-"+key);el.value=value;el.dispatchEvent(new Event("input"))}
  if(["physics","split","phase","noise"].includes(id)){
    const play=action("Play",()=>{if(timer){stop();return}play.textContent="Pause";timer=setInterval(()=>update("n",(values.n+1)%41),600)});
    function stop(){clearInterval(timer);timer=null;play.textContent="Play"}
    action("Single step",()=>update("n",Math.min(40,values.n+1)));action("Reset",()=>{stop();update("n",0)});
    const onHide=()=>{if(document.hidden)stop()};document.addEventListener("visibilitychange",onHide);
    cleanup=()=>{stop();document.removeEventListener("visibilitychange",onHide)}
  }
  if(id==="observe"){for(const [name,char] of [["Append Bull","B"],["Append Bear","D"]])action(name,()=>update("history",(values.history+char).slice(-160)))}
  function draw(){latest=render(values);display.innerHTML=latest}
  draw();
  if(id!=="notebook"){
    const feedback=document.createElement("output");
    action("Save experiment",()=>{try{const list=records();list.push({id,parameters:{...values},when:new Date().toISOString(),title:$("labtitle").textContent,summary:display.innerText.slice(0,5000),figure:display.querySelector("svg")?.outerHTML||null});localStorage.setItem(savedKey,JSON.stringify(list.slice(-40)));feedback.value="Saved to Research Notebook"}catch{feedback.value="Browser storage unavailable"}});control.append(feedback)
  }
}
function physics(v){const states=path(config(v),v.n,prepare(v.theta,v.phi,v.r));return '<div class="twocol">'+group(sphere(states,v.view))+stats(states.at(-1))+'</div><p class="mono">H = [['+fmt(v.d/2)+', '+fmt(v.o)+'], ['+fmt(v.o)+', '+fmt(-v.d/2)+']]. ℏ = 1.</p>'}
function split(v){const cfg={...ref,o:v.o??ref.o,d:v.d??0};const all=[v.ga,v.gb,1].map(g=>path({...cfg,g},v.n,[0,0,1],v.measure==="Every step"?1:0));const end=all.map(a=>a.at(-1));const prob=step([0,0,1],cfg),prob2=step([0,0,-1],cfg);return '<div class="twocol">'+all.slice(0,2).map((a,i)=>group('<div class="cap">System '+(i?"B":"A")+'<strong>'+pct(pop(a.at(-1)))+'</strong></div>'+sphere(a))).join('')+'</div>'+group(plot(all.map((a,i)=>({name:["System A","System B","Markov"][i],values:a.map(pop)}))))+table(["At step "+v.n,"System A","System B","Markov"],[["P(Bull)",...end.map(r=>pct(pop(r)))],["Purity",...end.map(r=>fmt(precision(r)))],["ρ",...end.map(density)]])+table(["Common one-step Q","Bull","Bear"],[["Bull",fmt(pop(prob)),fmt(1-pop(prob))],["Bear",fmt(pop(prob2)),fmt(1-pop(prob2))]])+'<p>Model-implied populations from an initial Bull state. The dashed and solid trajectories can diverge while both match the original one-day counts.</p>'}
function observation(v){if(!/^[BD]*$/i.test(v.history))return '<p>Use B for Bull and D for Bear. Each character represents one observed outcome.</p>';let r=prepare(v.theta,0,v.r),ll=0,rows=[];
  for(const [i,c] of [...v.history.toUpperCase()].entries()){const prior=r,evolved=step(r,config(v)),j=+(c==="D"),m=measure(evolved,v.eta,j);if(!m.post)return '<p>Observation '+(i+1)+' has probability zero. The posterior is undefined.</p>';r=m.post;ll+=Math.log(m.p);rows.push([i+1,c,vec(prior),vec(evolved),fmt(m.p),vec(r),fmt(ll)])}
  return '<div class="twocol">'+group(sphere([r]))+stats(r)+'</div><p>Next P(observed Bull) <b class="stat">'+pct(measure(step(r,config(v)),v.eta,0).p)+'</b> · sequence log likelihood '+fmt(ll)+'.</p><p class="mono">Bull operator diag('+fmt(Math.sqrt((1+v.eta)/2))+', '+fmt(Math.sqrt((1-v.eta)/2))+'). Bear exchanges the diagonal entries.</p>'+table(["Step","Symbol","Prior (x,y,z)","Evolved","Likelihood","Posterior","Σ log p"],rows)}
function mapView(v){
  const a=1346/2956,b=1346/2384;
  const loss=(omega,delta)=>{const cfg={...ref,o:omega,d:delta,g:v.g},u=1-pop(step([0,0,1],cfg)),l=pop(step([0,0,-1],cfg));return 2*((a-u)**2+(b-l)**2)};
  let cells="";const size=50;
  for(let j=0;j<size;j++)for(let i=0;i<size;i++){const e=loss(2*i/(size-1),2-4*j/(size-1)),light=24+60*Math.max(0,1+(Math.log10(Math.max(e,1e-8)))/6);cells+='<rect x="'+(50+i*7)+'" y="'+(18+j*3.8)+'" width="7.1" height="4" fill="hsl('+ (260-215*Math.min(1,-Math.log10(Math.max(e,1e-7))/6))+',60%,'+(103-light)+'%)"/>'}
  return group('<svg role="img" aria-label="One-step loss heatmap, coupling horizontal and detuning vertical" viewBox="0 0 450 250">'+cells+'<circle cx="'+(50+v.o/2*343)+'" cy="'+(18+(2-v.d)/4*186.2)+'" r="5" fill="none" stroke="black" stroke-width="2"/><text x="8" y="27">Δ +2</text><text x="12" y="205">−2</text><text x="50" y="230">0</text><text x="185" y="230">Coupling Ω</text><text x="390" y="230">2</text></svg>')+'<p>Squared loss at selected coordinates <b class="stat">'+loss(v.o,v.d).toExponential(6)+'</b>. Light gold traces the low-loss valleys. Vary γ to test the flat dimension.</p><a href="#split?o='+v.o+'&d='+v.d+'&ga='+v.g+'&gb=1">Compare the two dephasing choices in Split</a>'}
function phase(v){const series=[0,v.phi].map(ph=>path(config(v),v.n,prepare(Math.PI/2,ph)));return group(plot(series.map((a,i)=>({name:"Relative phase "+fmt(i?v.phi:0,2),values:a.map(pop)}))))+table(["Relative phase","Initial P(Bull)","Final vector","Final P(Bull)"],series.map((a,i)=>[i?v.phi:0,pct(pop(a[0])),vec(a.at(-1)),pct(pop(a.at(-1)))]))+'<p>A global phase cancels in the outer product. Relative phase changes the transverse direction on the sphere.</p>'}
function noise(v){const states=[0,v.freq,1].map(f=>path(config(v),v.n,[0,0,1],f));return group(plot(states.map((a,i)=>({name:["Unmeasured","Intermittent","Every step"][i],values:a.map(pop)}))))+table(["Evolution","Purity","Entropy (bits)","Coherence |ρ₀₁|"],states.map((a,i)=>{const r=a.at(-1);return [["Unmeasured","Intermittent","Every step"][i],fmt(precision(r)),fmt(entropy(r)),fmt(Math.hypot(r[0],r[1])/2)]}))}
function tomo(v){const r=prepare(v.theta,v.phi,v.r),rng=random(v.seed),axes=v.bases==="Z only"?[2]:[0,1,2],raw=[0,0,0],rows=[];
 for(const j of axes){let up=0;for(let i=0;i<v.shots;i++)up+=rng()<(1+r[j])/2;raw[j]=2*up/v.shots-1;rows.push(["XYZ"[j],up,v.shots-up,fmt(raw[j])])}
 const norm=Math.hypot(...raw),est=raw.map(x=>x/Math.max(1,norm));return table(["Basis","+1 shots","−1 shots","Sample mean"],rows)+'<p>Unconstrained length '+fmt(norm)+'. '+(norm>1?"Finite-sample estimate lies outside the ball. Euclidean projection rescales it to unit length.":"The sample estimate lies inside the Bloch ball.")+' '+(axes.length===1?"Unobserved X and Y are set to zero as one compatible completion.":"All three axes sampled.")+'</p>'+table(["Prepared ρ","Reconstructed ρ","Trace distance"],[[density(r),density(est),fmt(Math.hypot(...r.map((x,i)=>x-est[i]))/2)]])}
function circuits(v){let r=[0,0,1];const seq=v.seq.trim().toUpperCase().split(/\s+/).filter(Boolean),states=[r],gates={X:[[1,0,0],Math.PI],Y:[[0,1,0],Math.PI],Z:[[0,0,1],Math.PI],H:[[1,0,1],Math.PI],S:[[0,0,1],Math.PI/2],RX:[[1,0,0],v.angle],RY:[[0,1,0],v.angle],RZ:[[0,0,1],v.angle]};for(const gate of seq){if(!Object.hasOwn(gates,gate))return "<p>Supported gates are H, X, Y, Z, S, RX, RY and RZ, separated by spaces.</p>";r=rotate(r,...gates[gate]);states.push(r)}
 const rng=random(v.seed);let bull=0;for(let i=0;i<v.shots;i++)bull+=rng()<pop(r);return group('<p class="mono">|0〉 ─ '+seq.join(' ─ ')+' ─ M</p>'+sphere(states))+table(["Analytical P(0)","0 shots","1 shots"],[[pct(pop(r)),bull,v.shots-bull]])}
const parseCSV=s=>s.trim().split(/\r?\n/).map(r=>r.split(","));
async function research(id,current){
 const study=await data("data/study.json");if(!current())return;
 const sets=options("dataset","Dataset",["ECB","OrderFlow",...Object.keys(study).filter(x=>!["ECB","OrderFlow"].includes(x))]),h=options("h","Horizon",["1","5","10","20"]);
 if(id==="forecast"||id==="uncertainty"){
  const forecasts={};for(const name of sets.values){const lines=await data("data/predictions-"+name+".csv");forecasts[name]=parseCSV(lines)}if(!current())return;
  const model=options("model","Inspect model",["Instrument","HMM","Markov 1","Markov 2","Ridge logistic","Frequency","Majority","Persistence"]);
  mount(id,[sets,h,model],v=>{const s=study[v.dataset],rows=s.results.filter(r=>r.h===+v.h),u=s.uncertainty.find(r=>r.h===+v.h),rec=rows.find(r=>r.model===v.model);
   if(!rec)return "<p>The interval has too few observations for this horizon.</p>";
   if(id==="uncertainty"){return table(["Block size","Paired difference","2.5th percentile","97.5th percentile"],u.intervals.map(x=>[x.block,fmt(u.mean,6),fmt(x.lo,6),fmt(x.hi,6)]))+group(plot(u.intervals.map(x=>({name:"Block "+x.block,values:[...x.draws].sort((a,b)=>a-b)})),"Ordered bootstrap replicate","Mean Δ log loss",null))+'<p>Positive differences favor the HMM. Resampling uses matched forecast origins. These descriptive intervals assume locally representative blocks. Very short simulator series and nonstationary generators limit that interpretation.</p>'}
   const lines=forecasts[v.dataset],col=lines[0].indexOf(v.model),points=lines.slice(1).filter(x=>+x[1]===+v.h);
   return table(["Model","Origins","Log loss","Brier"],rows.map(r=>[r.model,r.n,fmt(r.logloss,5),fmt(r.brier,5)]))+group(plot([{name:v.model,values:points.map(x=>+x[col])}],"Held-out origin offset","Forecast P(up)"))+table(["Calibration bin count","Mean forecast","Observed up"],rec.bins.map(x=>[x[0],fmt(x[1]),fmt(x[2])]))+table(["Actual / predicted","Up","Down"],rec.confusion.map((x,i)=>[i?"Down":"Up",...x]))+'<p>Test observations start at index '+s.test_start+' of '+s.n+'. Forecasts condition only on the prefix through their origin. <a href="data/predictions-'+v.dataset+'.csv">Download all matched outcomes and predictions</a>.</p>'
  });return
 }
 if(id==="three"){const ad=await data("data/advanced.json");if(!current())return;const q=ad.qutrit;mount(id,[options("model","Transition matrix",Object.keys(q.matrices))],v=>table(["Start / next","Up","Neutral","Down"],q.matrices[v.model].map((row,i)=>[q.states[i],...row.map(x=>fmt(x))]))+table(["Model","Held-out log loss"],Object.entries(q.scores).map(([k,s])=>[k,fmt(s,6)]))+'<p>Three outcomes use a ±0.002 log-return band. All '+q.test_n+' targets are matched. The projective qutrit retains only observed populations between steps. The three-state HMM carries a filtered hidden distribution.</p>');return}
 const csv=parseCSV(await data("data/ecb-usd-eur.csv")).slice(1);const dates=csv.map(r=>r[0]),prices=csv.map(r=>+r[1]);
 const roll=parseCSV(await data("data/rolling_parameter_fits.csv")).slice(1);if(!current())return;
 const modes=options("definition","State definition",["Daily direction","Neutral band ±0.2%","20-fixing trend","Drawdown 3%","20-fixing volatility"]);
 mount(id,[modes,slider("i","ECB fixing index",756,prices.length-1,1,prices.length-1),slider("window","Lookback (fixings)",20,756,1,252)],v=>{
  const i=v.i,begin=Math.max(20,i-v.window+1);
  function classify(k){const r=Math.log(prices[k]/prices[k-1]);switch(v.definition){case "Daily direction":return r>=0?"Up":"Down";case "Neutral band ±0.2%":return r>.002?"Up":r<-.002?"Down":"Neutral";case "20-fixing trend":return prices[k]>=prices[k-20]?"Up":"Down";case "Drawdown 3%":return prices[k]/Math.max(...prices.slice(0,k+1))<.97?"Drawdown":"Near peak";default:{const rs=Array.from({length:20},(_,j)=>Math.log(prices[k-j]/prices[k-j-1]));const mean=rs.reduce((a,b)=>a+b)/20;return Math.sqrt(rs.reduce((a,b)=>a+(b-mean)**2,0)/19)>.006?"High vol":"Low vol"}}}
  const labels=Array.from({length:i-begin+1},(_,j)=>classify(begin+j)),classes=[...new Set(labels)],counts=classes.map(()=>classes.map(()=>0));for(let j=1;j<labels.length;j++)counts[classes.indexOf(labels[j-1])][classes.indexOf(labels[j])]++;
  const row=k=>[dates[k],prices[k],classify(k),fmt(Math.log(prices[k]/prices[k-1]),6)];
  return '<p>European Central Bank · USD per EUR · '+dates[begin]+' to '+dates[i]+'. Transformed here into fixing changes and trailing labels.</p>'+group(plot([{name:"USD per EUR",values:prices.slice(begin,i+1)}],"Published fixing offset","USD / EUR",null))+table(["Start / next",...classes],counts.map((r,j)=>[classes[j],...r.map(x=>r.reduce((a,b)=>a+b)?fmt(x/r.reduce((a,b)=>a+b)):"Undefined")]))+table(["Date","Reference rate","Trailing label","Log change"],Array.from({length:Math.min(8,labels.length)},(_,j)=>row(i-j)))+(id==="time"?'<h3>Original SPY rolling fits</h3>'+table(["Endpoint","Ω","Δ","p","Saved loss"],roll)+'<p>Recorded grid representatives. Detuning varies along an observationally equivalent family.</p>':'')+'<a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html">ECB source and publication calendar</a>'
 });
}
export async function openLab(id,current){
 cleanup();cleanup=()=>{};
 if(["forecast","uncertainty","regime","timeline","time","three"].includes(id))return research(id,current);
 if(id==="physics")return mount(id,[o,d,g,p,t,n,angle,phi,length,options("reverse","Damping direction",["Bear to Bull","Reverse"]),slider("view","View rotation",-3.14,3.14,.02,.48)],physics);
 if(id==="split")return mount(id,[{...n},slider("ga","System A · γ",0,1,.01,0),slider("gb","System B · γ",0,1,.01,.35),o,d,options("measure","Intermediate readout",["Unmeasured","Every step"])],split);
 if(id==="observe")return mount(id,[eta,o,d,g,p,angle,length,{key:"history",label:"Observed history (B / D)",text:true,val:"BDB"}],observation);
 if(id==="map")return mount(id,[{...o,max:2},d,g],mapView);
 if(id==="phase")return mount(id,[{...phi,val:1.57},o,d,g,p,n],phase);
 if(id==="noise")return mount(id,[{...g,val:.35},p,options("reverse","Damping direction",["Bear to Bull","Reverse"]),slider("freq","Measurement spacing",1,10,1,3),{...n,val:16}],noise);
 if(id==="ensemble")return mount(id,[{...n,val:12},slider("count","Family members",2,24,1,8)],v=>{const series=Array.from({length:v.count},(_,i)=>path({...ref,g:i/(v.count-1)},v.n).map(pop));const rows=Array.from({length:v.n+1},(_,i)=>{const s=series.map(a=>a[i]).sort((a,b)=>a-b);return [i,fmt(s[0]),fmt((s[Math.floor((s.length-1)/2)]+s[Math.floor(s.length/2)])/2),fmt(s.at(-1))]});return group(plot([0,1,2].map((k)=>({name:["Minimum","Median","Maximum"][k],values:rows.map(r=>+r[k+1])}))))+table(["Step","Minimum","Median","Maximum"],rows)+"<p>Uniformly spaced dephasing values describe structural ambiguity. The envelope has no sampling coverage interpretation.</p>"});
 if(id==="tomography")return mount(id,[{...angle,val:1.2},{...phi,val:.7},length,shots,seed,options("bases","Bases",["X, Y and Z","Z only"])],tomo);
 if(id==="circuits")return mount(id,[{key:"seq",text:true,label:"Gate sequence",val:"H S RX"},slider("angle","Rotation (radians)",-3.14,3.14,.01,.8),shots,seed],circuits);
 if(["optimizer","engine"].includes(id)){const audit=await data("data/audit.json"),js=await data("data/js-parity.json");if(!current())return;const trace=audit.bench["bounded optimizer"].trace;return mount(id,[slider("i","Objective evaluation",1,trace.length,1,trace.length)],v=>table(["Method","Evaluations","Wall seconds","Squared loss"],Object.entries(audit.bench).map(([k,b])=>[k,b.evaluations,fmt(b.seconds,7),b.loss.toExponential(4)]))+group(plot([{name:"Recorded bounded evaluations",values:trace.slice(0,v.i).map(r=>Math.log10(Math.max(r[3],1e-32)))}],"Evaluation offset","log₁₀ squared loss",null))+table(["Parity fixture","Maximum error"],[...Object.entries(audit.errors),["JS Bloch coordinates",js.max_bloch_difference]].map(([k,x])=>[k,x.toExponential(4)]))+'<p>Single runs on '+audit.machine.system+' '+audit.machine.chip+'. Libraries and raw traces are in the <a href="data/audit.json">native evidence</a>.</p>')}
 if(id==="archive")return mount(id,[],()=>'<h2>Original Q Lab work</h2><p>Medhansh Verma developed <i>Quantum Two-Level Oscillation Model of Bull–Bear Market Regimes</i> at TJ Quantum Lab. The notebook recorded 5,341 SPY return signs and 5,340 transitions. The new derivations, software and experiments involved AI-assisted development.</p><div class="gridlinks"><a href="https://qlab.sites.tjhsst.edu/projects/detail/135/">Original listing</a><a href="archive/ledger.json">Provenance ledger</a><a href="archive/recorded/quantum_bull_bear_colab.ipynb">Colab notebook</a><a href="archive/recorded/short_term_pipeline.ipynb">Short pipeline</a><a href="data/rolling_parameter_fits.csv">Rolling fits</a></div><h3>One-step test matrix errors as recorded</h3>'+table(["Fit","Squared error"],[["Classical Markov","0.000367840"],["One-step quantum grid","0.000431808"],["Fit to matrix powers","0.000323471"]])+'<p>The standalone PNGs were blank. This rolling figure is recovered from Colab cell 19.</p><img style="max-width:100%" src="archive/recorded/quantum_bull_bear_colab-cell19-out0.png" alt="Original rolling Bull-to-Bull and Bear-to-Bull transition probabilities across calendar windows">');
 if(id==="notebook"){
  const list=records();if(!list.length){$("display").textContent="Save an experiment from any instrument to begin a local notebook.";return}
  mount(id,[options("index","Saved experiment",list.map((x,i)=>String(i+1)),String(list.length))],v=>{const rec=list[+v.index-1];return '<h2>'+safe(rec.title)+'</h2><p>'+safe(rec.when)+'</p><pre>'+safe(JSON.stringify(rec.parameters,null,2))+'</pre><a href="#'+encodeURIComponent(rec.id)+'?'+new URLSearchParams(rec.parameters).toString()+'">Restore configuration</a><pre>'+safe(rec.summary)+'</pre>'});
  for(const kind of ["JSON","CSV","SVG","Markdown"]){const b=document.createElement("button");b.textContent="Export "+kind;b.onclick=()=>{const rec=list[+$("control-index").value-1],lines=rec.summary.split('\n');let content,ext=kind.toLowerCase();if(kind==="JSON")content=JSON.stringify(rec,null,2);if(kind==="CSV")content=lines.map(x=>x.split('\t').map(c=>'"'+c.replaceAll('"','""')+'"').join(",")).join('\n');if(kind==="Markdown"){ext="md";content="# "+rec.title+"\n\n"+JSON.stringify(rec.parameters)+"\n\n"+rec.summary}if(kind==="SVG"){if(!rec.figure){$("display").append(" This experiment has no SVG figure.");return}content=rec.figure.replace("<svg ","<svg xmlns=\"http://www.w3.org/2000/svg\" ").replaceAll("var(--violet)","#7957a3").replaceAll("var(--gold)","#ac7028").replaceAll("var(--line)","#82728b").replaceAll("var(--teal)","#327870").replaceAll("var(--text)","#332638")}download("superposition-"+rec.id+"."+ext,content)};$("controls").append(b)}
 }
}
