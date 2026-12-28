const stops=[...document.querySelectorAll("[data-stop]")];
function trackStops(media){
 media.add("all",()=>{
  const stage=document.querySelector(".stage"),scene=document.querySelector(".street-scene");
  const targets=[stage,scene,document.querySelector(".verdict"),document.querySelector(".directory")];
  let offsets=[];
  function measure(){
    offsets=targets.map(el=>el.getBoundingClientRect().top+scrollY-72);
    offsets[0]=0;
    if(getComputedStyle(scene).position==="absolute") offsets[1]=stage.parentElement.offsetHeight-stage.offsetHeight;
    update();
  }
  function update(){
    const current=offsets.reduce((n,y,i)=>scrollY+innerHeight*.32>=y?i:n,0);
    stops.forEach((s,i)=>{
      if(s.classList.contains("here")!==(i===current)){
       s.classList.toggle("here",i===current);
       s.setAttribute("aria-current",i===current?"step":"false");
      }
      if(i) s.previousElementSibling.style.setProperty("--part",Math.max(0,Math.min(1,(scrollY-offsets[i-1])/(offsets[i]-offsets[i-1]))));
    });
  }
  stops.forEach((s,i)=>s.onclick=()=>glide?glide.scrollTo(offsets[i],{duration:1.05}):window.scrollTo(0,offsets[i]));
  const size=new ResizeObserver(measure);
  targets.forEach(el=>size.observe(el));size.observe(stage.parentElement);
  measure();window.addEventListener("scroll",update,{passive:true});
  return ()=>{size.disconnect();window.removeEventListener("scroll",update);stops.forEach(s=>s.onclick=null)};
 });
}
function labelTheme(){
  const target=lightMode?"Nachtschicht":"U-Bahn";
  $("edition").title="Switch to "+target;
  $("edition").setAttribute("aria-label","Switch to "+target);
  $("edition").innerHTML=icon(lightMode?"moon":"sun");
  lucide.createIcons();
}
labelTheme();
$("edition").onclick=()=>{
  lightMode=!lightMode;edition=lightMode?"bahn":"night";
  document.documentElement.dataset.mode=lightMode?"light":"dark";
  document.documentElement.dataset.tone=edition;
  const url=new URL(location.href);url.searchParams.set("tone",edition);
  history.replaceState(null,"",url);
  labelTheme();window.dispatchEvent(new Event("editionchange"));
  if($("canvas"))draw();
};
const findButton=document.createElement("button");
findButton.id="jump";findButton.setAttribute("aria-label","Search views");findButton.title="Find a view (Ctrl K)";
findButton.innerHTML=icon("search")+'<kbd>Ctrl K</kbd>';
$("edition").before(findButton);
lucide.createIcons();
function jump(){
 dialog('<h3>Find a view</h3><input type="search" autocomplete="off" placeholder="Search maps, vouchers, forecasts…" id="query" aria-label="Find a view"><div id="matches"></div>');
 const field=$("query");
 const synonyms={dispatch:"courier map bike routing",causal:"voucher test uplift",hub:"map warehouse locations",commercial:"fees profit margin",home:"map dashboard operations",network:"zones geography map",twin:"staffing shifts demand",incident:"alerts delays"};
 function search(){
  const list=Object.keys(pages).filter(k=>(k+" "+pages[k][0]+" "+(synonyms[k]||"")).toLowerCase().includes(field.value.trim().toLowerCase()));
  $("matches").innerHTML=list.map(k=>'<a href="#'+k+'">'+icon(pages[k][1])+pages[k][0]+'</a>').join("")||"<p>No matching view</p>";
  lucide.createIcons();
 }
 field.oninput=search;search();field.focus();
 $("matches").onclick=e=>{if(e.target.closest("a"))dialogClose()};
 $("detail").onkeydown=e=>{
  const all=[field,...document.querySelectorAll("#matches a")];
  if(e.key==="Enter"&&e.target===field)all[1]?.click();
  if(["ArrowDown","ArrowUp"].includes(e.key)){
    e.preventDefault();all[(all.indexOf(e.target)+(e.key==="ArrowDown"?1:-1)+all.length)%all.length].focus();
  }
 };
 $("dialog").addEventListener("close",()=>{$("detail").onkeydown=null},{once:true});
}
findButton.onclick=jump;
document.addEventListener("keydown",e=>{
 if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==="k"){e.preventDefault();if(!$("dialog").open)jump()}
});
document.addEventListener("pointerdown",e=>{if(!e.target.closest("nav,#menu"))nav.classList.remove("open")});
const collate=new Intl.Collator("en",{numeric:true,sensitivity:"base"});
function sortable(){
 for(const table of document.querySelectorAll("table:not([data-sortable])")){
  if(!table.tHead||table.rows.length<3)continue;
  table.dataset.sortable="true";
  const heads=[...table.tHead.rows[0].cells];
  heads.forEach((cell,i)=>{
    const button=document.createElement("button");
    button.textContent=cell.textContent;
    button.className="sort";
    button.onclick=()=>{
      const direction=cell.getAttribute("aria-sort")==="ascending"?-1:1;
      heads.forEach(c=>c.removeAttribute("aria-sort"));
      cell.setAttribute("aria-sort",direction===1?"ascending":"descending");
      const tbody=table.tBodies[0];
      const key=r=>r.cells[i].textContent.trim();
      const number=s=>Number(s.replace(/[€,%]/g,"").replace("−","-"));
      const entries=[...tbody.rows].map(row=>({row,value:key(row)}));
      const numeric=entries.every(e=>e.value&&Number.isFinite(number(e.value)));
      entries.sort((a,b)=>direction*(numeric?number(a.value)-number(b.value):collate.compare(a.value,b.value)));
      tbody.append(...entries.map(e=>e.row));
    };
    cell.replaceChildren(button);
  });
 }
}
let land;
async function loadLand(){land??=await get("/land.json")}
function baseMap(ctx,project,w,h){
 const line=pts=>pts.forEach((pt,i)=>{const [x,y]=project(pt);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y)});
 ctx.save();ctx.fillStyle="#edeae0";ctx.fillRect(0,0,w,h);
 for(const [type,ink] of [["tracks","#d9d4c9"],["green","#c6dbad"],["water","#8fcac4"]]){
  ctx.fillStyle=ink;
  for(const polygon of land[type]){
   ctx.beginPath();polygon.forEach(line);ctx.fill("evenodd");
  }
 }
 ctx.beginPath();staticMap.roads.forEach(line);ctx.strokeStyle="#fffef9";ctx.lineWidth=1.15;ctx.stroke();
 ctx.beginPath();land.major.forEach(i=>line(staticMap.roads[i]));
 ctx.lineWidth=2.65;ctx.strokeStyle="#d6c9b0";ctx.stroke();
 ctx.lineWidth=1.55;ctx.strokeStyle="#fffcf0";ctx.stroke();ctx.restore();
}
