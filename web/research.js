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
 if(key==='start')return `<section class="hero"><div><div class="eyebrow">BERLIN STREET SIMULATION</div><h1>How should Berlin <em>dispatch?</em></h1><p>Replay a shift with 24 couriers and compare five ways to assign orders. See when batching saves money and what it costs in delivery time.</p><div class="bar"><button class="primary" onclick="location.hash='dispatch'">Compare dispatch policies →</button><a href="#home">Open control tower</a><a href="#career">Interview lab</a></div></div><div>${player()}<small>${p.name} · Seed 0 · Simulated couriers on Berlin Detailnetz streets</small></div></section>
<div class="proof">${[['€369','Mean saving per shift vs nearest'],['18,548','Berlin street links'],['7.69M','Orders in the five-city replay'],['30','Matched dispatch seeds']].map(([n,l])=>`<div><b>${n}</b>${l}</div>`).join('')}</div>
<div class="title"><h1>Six decisions inside Knoten</h1><div class="grow"></div><button onclick="$('tour').click()">Take a guided tour →</button></div><div class="grid">${studies.map(([label,q,result,link])=>`<a class="case card pad" href="#${link}"><small>${label} ↗</small><h3>${q}</h3><p>${result}</p></a>`).join('')}</div>
<div class="card pad"><h3>From streets to decisions</h3><p>Public roads, residents and rainfall anchor the geography. I generated the customer activity and operating costs to test decisions under controlled conditions.</p><div class="bar"><a href="#catalog">Public sources</a> → <a href="#architecture">DuckDB & dbt</a> → <a href="#research">Research lab</a> → <a href="#assistant">Evidence explorer</a></div><div class="bar"><a href="${repo}">GitHub ↗</a><a href="${repo}/blob/main/docs/research.md">Case studies & methods ↗</a><a href="#market">Berlin population audit</a></div></div>`
 if(key==='dispatch')return title('Street dispatch',`<label>Policy<select onchange="selected=this.selectedIndex;render()">${options(rows.map(x=>x.name),p.name)}</select></label>`)+stats({'Shift contribution':'€'+num(p.margin),'Fulfilment':p.minutes+' min','On time':p.reliability+'%','Utilization':p.utilization+'%'})+`<div class="split">${player()}<div class="card pad"><h3>${p.name}</h3><p>€${p.delta} per shift relative to nearest-first. Paired 95% interval €${p.ci_low} to €${p.ci_high}.</p><p>${dot(colors[0])}To pickup<br>${dot(colors[1])}To customer<br>${dot(colors[3])}Multi-order leg<br>${dot(colors[2])}Merchant</p><p>Numbers identify couriers. The clock shows elapsed hours and minutes. Stationary couriers drop off the map until their next trip.</p><small>Seed 0 replay · shift metrics average 30 seeds · 140 orders per run</small></div></div>`+table(rows)+`<p>Reliability uses all placed orders. Fulfilment time covers completed orders. Margin in EUR. <a href="${repo}/blob/main/dispatch/README.md">Policy rules and cost assumptions ↗</a></p>`
 return title('Research laboratory')+stats({'Published p-median':benchmark.published,'MILP optimum':benchmark.exact,'Greedy cost':benchmark.greedy,'Solver time':benchmark.solver_ms+' ms'})+`<div class="note">I reproduced the OR-Library pmed1 optimum on 100 nodes and five sites. Dijkstra and Floyd–Warshall agreed on every distance. This tests solver mechanics independently of Berlin demand.</div>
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
 $('findings').innerHTML=`<div class="note"><b>${esc(r.kind)}</b><br>${esc(r.answer)}</div><div class="grid"><div class="card pad"><h3>${esc(value.replaceAll('_',' '))}</h3>${r.rows.map(x=>`<div>${esc(x[label])} · ${num(x[value])}</div><div class="track"><div style="width:${100*Math.abs(x[value])/max}%;--c:#51dfcb"></div></div>`).join('')}</div><div class="card pad"><h3>Evidence trail</h3><ol>${r.steps.map(s=>'<li>'+esc(s)+'</li>').join('')}</ol><p>${esc(r.evidence)}</p><a href="${r.link}">Inspect model →</a><details><summary>Executed calculation</summary><code>${esc(r.sql||r.evidence)}</code></details></div></div>${table(r.rows)}<br>`
}

