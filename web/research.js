const repo="https://github.com/karanzaveri/knoten"
let simulation, audit, benchmark, evaluation, investigationCards, animation, selected=2, cursor=72, running=!matchMedia('(prefers-reduced-motion: reduce)').matches
const studies=[
['Hub strategy','Should we sign the lease?','Mitte + Schöneberg reaches 55.05% of the study population in 20 minutes. I’d require €8.28 per order before network costs.','hub'],
['Voucher incrementality','Did the voucher pay back?','Repeat purchase rose 4.35 points, but contribution fell €0.92 per eligible customer. I’d stop the current offer.','assistant'],
['Staffing','Which shifts earn their keep?','On a high-demand Berlin day, revised staffing improved expected contribution by €2,482. The downside still warrants a pilot.','twin'],
['Dispatch','Are two drops better than one?','Batching saved €369 per shift over nearest-first. Cost matching delivered more orders on time.','dispatch'],
['Forecasts','How many orders should we plan for?','Across five cities the booster cut WAPE from 19.19% to 15.15% over three held-out weeks.','forecast'],
['Incidents','Why did delivery performance slip?','Across the network, late or cancelled outcomes rose 22.6 points by 22:00. Start with Berlin Core dispatch waits.','incident']]
function player(){
return `<div class="theatre"><canvas id="street" aria-label="Animated Berlin street routes for the selected dispatch policy"></canvas><div class="film-label">${dot(colors[1])} Berlin · <span id="moving"></span> moving</div><div class="film-bar"><button id="pause" onclick="toggleFilm()">${running?'Pause':'Play'}</button><input id="scrub" aria-label="Shift minute" type="range" min="0" max="180" value="${cursor}" oninput="cursor=+this.value;running=false;$('pause').innerText='Play'"><span id="time"></span></div></div>`}
function toggleFilm(){running=!running;$('pause').textContent=running?'Pause':'Play'}
function runAnimation(){
 const canvas=$('street'),ctx=canvas.getContext('2d'),base=document.createElement('canvas'),bg=base.getContext('2d')
 const theme = matchMedia("(prefers-color-scheme: light)")
 let last=performance.now(),w,h,tracks,project,light,palette
 function resize(){
  w=canvas.clientWidth;h=canvas.clientHeight
  light = theme.matches
  const style = getComputedStyle(canvas)
  palette = Object.fromEntries(["bg","roads","label","hub","pickup","batch","drop"].map(
   key => [key, style.getPropertyValue("--map-" + key).trim()]
  ))
  const ratio=Math.min(devicePixelRatio,2),scale=Math.min(w/.239,h/.185)
  canvas.width=base.width=w*ratio;canvas.height=base.height=h*ratio
  ctx.scale(ratio,ratio);bg.scale(ratio,ratio)
  project=([x,y])=>[w/2+(x-13.408)*scale,h/2-(y-52.513)*scale*1.64]
  bg.fillStyle=palette.bg;bg.fillRect(0,0,w,h)
  bg.beginPath()
  for(let road of staticMap.roads)road.forEach((point,i)=>i?bg.lineTo(...project(point)):bg.moveTo(...project(point)))
  bg.strokeStyle=palette.roads;bg.lineWidth=.85;bg.stroke()
  bg.font='600 11px Inter'
  for(let hub of staticMap.hubs){
   let [x,y]=project([hub.lon,hub.lat])
   bg.fillStyle=palette.hub;bg.fillRect(x-4,y-4,8,8)
   bg.fillStyle=palette.label;bg.fillText(hub.name,x+7,y-7)
  }
  tracks=simulation.runs[selected].trips.map(t=>{
   const points=t.path.map(project),lengths=[0]
   for(let i=1;i<points.length;i++)lengths.push(lengths[i-1]+Math.hypot(points[i][0]-points[i-1][0],points[i][1]-points[i-1][1]))
   return {...t,points,lengths}
  })
 }
 function paint(now){
  if(!canvas.isConnected)return
  animation=requestAnimationFrame(paint)
  if(now-last<33)return
  if(running)cursor=(cursor+Math.min(100,now-last)*.003)%180
  last=now
  if(w!==canvas.clientWidth||h!==canvas.clientHeight||light!==theme.matches)resize()
  ctx.drawImage(base,0,0,w,h)
  const moving=tracks.filter(t=>cursor>=t.start&&cursor<t.end)
  for(const t of moving){
    const distance=t.lengths.at(-1)*(cursor-t.start)/(t.end-t.start)
    let i=t.lengths.findIndex(l=>l>distance)
    if(i<1)continue
    let a=t.points[i-1],b=t.points[i],fraction=(distance-t.lengths[i-1])/(t.lengths[i]-t.lengths[i-1])
    let x=a[0]+fraction*(b[0]-a[0]),y=a[1]+fraction*(b[1]-a[1])
    const c=t.leg==='pickup'?palette.pickup:t.orders>1?palette.batch:palette.drop
    ctx.beginPath();ctx.moveTo(x,y)
    for(let n=i;n<t.points.length;n++)ctx.lineTo(...t.points[n])
    ctx.lineWidth=2;ctx.strokeStyle=c;ctx.stroke()
    ctx.beginPath();ctx.arc(x,y,7,0,2*Math.PI);ctx.fillStyle=c;ctx.fill()
    ctx.strokeStyle='#09101a';ctx.stroke()
    ctx.font='bold 9px Inter';ctx.textAlign='center';ctx.fillStyle='#09101a';ctx.fillText(t.courier,x,y+3)
  }
  $('moving').textContent=moving.length;$('time').textContent=clock(Math.floor(cursor));$('scrub').value=cursor
 }
 paint(last+40)
}
async function researchView(key){
 if(!simulation)[simulation,staticMap,geo,audit,benchmark,evaluation]=await Promise.all(['dispatch','map','geo','audit','benchmark','evaluation'].map(n=>get('/'+n+'.json')))
 const rows=simulation.policies,p=rows[selected]
 if(key==='start')return `
<div class="journey">
<section class="stage">
  <div class="photograph">
    <div class="poster"><div class="type" aria-hidden="true">LAST MILE</div><div class="cutout"></div></div>
    <div class="pitch">
      <h1>What does a faster<br>delivery cost?</h1>
      <button onclick="enterReplay()">Follow the shift ${icon('arrow-down')}</button>
      <a href="#home">Control tower ↗</a>
    </div>
    <div class="signature"><i></i> Berlin &nbsp; DE &nbsp; / &nbsp; 52°31′ N &nbsp; 13°24′ E</div>
  </div>
  <div class="street-scene">
    <div class="decision">
      <div class="kicker">01 &nbsp; / &nbsp; Dispatch replay</div><h2>One shift.<br>Five ways to run it.</h2>
      <p>Same 140 orders. Same 24 riders. Change the rule and watch the routes redraw.</p>
      <label>Dispatch rule<select id="rule" onchange="switchRule(this.selectedIndex)">${options(rows.map(x=>x.name),p.name)}</select></label>
      <div class="results" aria-live="polite"></div>
      <small>Average over 30 modelled Berlin shifts</small>
      <a href="#dispatch">Compare all five rules ↗</a>
    </div>
    <div class="screen">${player()}</div>
  </div>
</section>
</div>
<section class="verdict">
 <div class="mesh" aria-hidden="true"></div>
 <div class="finding-copy">
  <div class="kicker">02 &nbsp; / &nbsp; The cost of dispatch</div>
  <h2>€<span id="saving">${rows[2].delta.toFixed(2)}</span></h2>
  <h3>saved per shift.</h3>
  <p>Batching cut the average shift loss from €${Math.abs(rows[0].margin)} to €${Math.abs(rows[2].margin)}. Cost-optimized dispatch delivered ${(rows[3].reliability-rows[2].reliability).toFixed(2)} percentage points more orders on time.</p>
  <a href="#dispatch">Compare the trade-off ${icon('arrow-up-right')}</a>
 </div>
 <div class="ledger"><div class="ledger-head">Shift contribution <span>On time</span></div>
 ${[0,2,3].map(i=>`<button onclick="selected=${i};location.hash='dispatch'"><span>${rows[i].name}</span><b>−€${Math.abs(rows[i].margin).toFixed(2)}</b><strong>${rows[i].reliability}%</strong><i style="width:${100*rows[i].margin/rows[0].margin}%"></i></button>`).join('')}
 <small>30 matched Berlin shifts · Rounded averages</small></div>
</section>
<section class="directory"><div class="kicker">03 &nbsp; / &nbsp; Case studies</div><h2>Inside Knoten</h2>
${studies.map(([label,q,result,link],i)=>`<a href="#${link}"><span><em>0${i+1}</em>${label}</span><b>${q}</b><span class="finding">${result}</span>${icon('arrow-up-right')}</a>`).join('')}
</section>
<footer><span>Karan Zaveri</span><a href="#catalog">Data sources</a><a href="#architecture">Architecture</a><a href="${repo}">GitHub ↗</a></footer>`
 if(key==='dispatch')return title('Courier dispatch',`<label>Policy<select onchange="selected=this.selectedIndex;render()">${options(rows.map(x=>x.name),p.name)}</select></label>`)+stats({'Shift contribution':num(p.margin).replace('-', '−€'),'Fulfilment':p.minutes+' min','On time':p.reliability+'%','Utilization':p.utilization+'%'})+`<div class="split">${player()}<div class="card policy-list">
    ${head("On-time delivery")}
    ${rows.map((r,i)=>`<button class="policy-row" aria-pressed="${selected===i}" onclick="selected=${i};render()">
      <span>${r.name}</span><b>${r.reliability}%</b>
      <span class="meter"><i style="width:${r.reliability}%"></i></span>
    </button>`).join("")}
    <div class="pad"><strong>€${p.delta} per shift vs. nearest-first</strong>
    <p>Paired 95% interval from €${p.ci_low} to €${p.ci_high}.</p>
    <small>30 matched shifts · 140 orders each · Replay seed 0</small></div>
  </div></div>
  <div class="key">${dot(colors[0])}Pickup ${dot(colors[1])}Delivery ${dot(colors[3])}Batch ${dot(colors[2])}Merchant <span>Numbers identify moving couriers.</span></div>`+table(rows)+`<p>Reliability uses all placed orders. Fulfilment time covers completed orders. Margin in EUR. <a href="${repo}/blob/main/dispatch/README.md">Policy rules and cost assumptions ↗</a></p>`
 return title('Research benchmarks')+stats({'Published p-median':benchmark.published,'MILP optimum':benchmark.exact,'Greedy cost':benchmark.greedy,'Solver time':benchmark.solver_ms+' ms'})+`<div class="note">I reproduced the OR-Library pmed1 optimum on 100 nodes and five sites. Dijkstra and Floyd–Warshall agreed on every distance. This tests solver mechanics independently of Berlin demand.</div>
<div class="bar"><a href="https://people.brunel.ac.uk/~mastjjb/jeb/orlib/pmedinfo.html">OR-Library ↗</a><a href="#forecast">Forecast backtests</a><a href="#causal">Estimator stress tests</a><a href="#hub">Location models</a><a href="#dispatch">Dispatch replay</a></div>`+table(rows.map(r=>({policy:r.name,'Mean €':r.margin,'Storm €':r.storm_margin,'On time %':r.reliability,'Mean run ms':r.ms,'Paired 95% Δ €':r.ci_low+' to '+r.ci_high})))+`<div class="note">${evaluation.passed} bilingual answer checks · ${evaluation.abstentions} correct abstentions · median ${evaluation.median_ms} ms. <a href="#assistant">Inspect executed queries</a></div>`+populationAudit()
}
function populationAudit(){return `<div class="card pad"><h3>Where did the other half of Berlin go?</h3><p>The model represents ${audit.study_pct_register}% of the 31 December 2024 register. The study boundary accounts for almost all of the gap.</p>${table([['Registered residents',audit.registered_residents],['Citywide block total',audit.city_block_population],['Outside bounding box',audit.outside_bbox],['Centroid outside study area',audit.removed_by_centroid],['Retained population',audit.study_population],['Lost in aggregation',audit.aggregation_loss]].map(([stage,residents])=>({stage,residents})))}<p>The citywide block layer is ${audit.register_residual} below the register. The remaining difference is unresolved.</p><a href="${audit.register_url}">Official register ↗</a> · <a href="${audit.methodology_url}">Block methodology ↗</a></div>`}
async function investigations(){
 investigationCards=await get('/analyst.json')
 return title('Evidence explorer')+`<div class="bar">${investigationCards.map((r,i)=>`<button onclick="showEvidence(investigationCards[${i}])">${esc(r.question)}</button>`).join('')}</div><form class="bar" onsubmit="event.preventDefault();investigateText($('prompt').value)"><input id="prompt" required maxlength="100" class="grow" placeholder="Should we expand the voucher?" aria-label="Investigation question"><button class="primary">Investigate</button></form><section id="findings"></section>`
}
async function investigateText(q){showEvidence(await get('/api/investigate?q='+encodeURIComponent(q)))}
function showEvidence(r){
 if(!r||r.abstain){$('findings').textContent="Choose one of the six supported questions above.";return}
 let {label,value}=r.chart,max=Math.max(1,...r.rows.map(x=>Math.abs(x[value])))
 $('findings').innerHTML=`<div class="note"><b>${esc(r.kind)}</b><br>${esc(r.answer)}</div><div class="grid"><div class="card pad"><h3>${esc(value === "eur" ? "Cost by category (€)" : value.replaceAll("_"," "))}</h3>${r.rows.map(x=>`<div>${esc(x[label])} · ${num(x[value])}</div><div class="track"><div style="width:${100*Math.abs(x[value])/max}%;--c:#51dfcb"></div></div>`).join('')}</div><div class="card pad"><h3>Evidence trail</h3><ol>${r.steps.map(s=>'<li>'+esc(s)+'</li>').join('')}</ol><p>${esc(r.evidence)}</p><a href="${r.link}">Inspect model →</a><details><summary>Executed calculation</summary><code>${esc(r.sql||r.evidence)}</code></details></div></div>${table(r.rows)}<br>`
}

