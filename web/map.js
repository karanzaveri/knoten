let layer = "Routes",
  zoom = 1,
  pan = [0, 0],
  networkData,
  mode = "cost",
  k = 2,
  minutes = 20,
  vehicle = "bike",
  closure = false,
  anchor = true;
function mapCard(name, wide = false) {
  return (
    head(
      name,
      `<select aria-label="Map layer" onchange="layer=this.value;draw() ">${options(page==="hub"?["Routes", "Population", "Catchments", "Districts"]:["Routes","Population","Districts"], layer)}</select><button class="flat" aria-label="Full screen" onclick="document.fullscreenElement?document.exitFullscreen():$('map').requestFullscreen()">${icon("maximize")}</button>`,
    ) +
    `<div class="map ${wide ? "wide" : ""}" id="map"><canvas id="canvas" aria-label="Berlin road network. Use arrow keys and Enter or select a hub or delivery area for details."></canvas><div class="controls"><button aria-label="Zoom in" onclick="scaleMap(1.25)">+</button><button aria-label="Zoom out" onclick="scaleMap(.8)">−</button><button aria-label="Reset map" onclick="pan=[0,0];zoom=1;draw()">${icon("locate-fixed")}</button></div><div class="legend" id="legend"></div><div id="tip" class="tip" hidden></div><span class="credit">Berlin Detailnetz · AfS 2024 · <a href="#catalog">Sources</a></span></div>`
  );
}
function scaleMap(f) {
  zoom = Math.min(6, Math.max(0.7, zoom * f));
  draw();
}
let observer,
  markers = [];
function mountMap(data) {
  networkData = data;
  let canvas = $("canvas"),
    start;
  if (!canvas) return;
  observer?.disconnect();
  observer = new ResizeObserver(draw);
  observer.observe(canvas);
  canvas.onpointerdown = (e) => {
    start = [e.clientX, e.clientY, ...pan];
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove = (e) => {
    if (start) {
      pan = [start[2] + e.clientX - start[0], start[3] + e.clientY - start[1]];
      draw();
      return;
    }
    let point = nearest(e);
    $("tip").hidden = !point;
    if (point)
      $("tip").textContent =
        point.item.name + " · " + (point.item.plz || "Hub");
  };
  canvas.onpointerup = (e) => {
    if (start && Math.hypot(e.clientX - start[0], e.clientY - start[1]) < 5) {
      let point = nearest(e);
      if (point) showPlace(point.item);
    }
    start = null;
  };
  canvas.onpointercancel = () => (start = null);
  canvas.onpointerleave = () => { $("tip").hidden=true; };
  canvas.tabIndex=0;
  let index=-1;
  canvas.onkeydown=e=>{
    if(!markers.length)return;
    if(e.key==="Enter"&&index>=0){showPlace(markers[index].item);return}
    if(e.key==="Escape"){$("tip").hidden=true;index=-1;draw();return}
    if(!["ArrowRight","ArrowLeft"].includes(e.key))return;
    e.preventDefault();
    index=(index+markers.length+(e.key==="ArrowRight"?1:-1))%markers.length;
    draw();
    const m=markers[index], ctx=canvas.getContext("2d");
    ctx.beginPath();ctx.arc(m.x,m.y,17,0,Math.PI*2);ctx.strokeStyle="#181916";ctx.lineWidth=2;ctx.stroke();
    $("tip").hidden=false;$("tip").textContent=m.item.name+" · Enter for details";
  };
  function nearest(e) {
    return markers
      .slice()
      .reverse()
      .find((p) => Math.hypot(p.x - e.offsetX, p.y - e.offsetY) < 11);
  }
  draw();
}
function showPlace(item) {
  dialog(
    "<h3>" +
      esc(item.name) +
      "</h3>" +
      table(Object.entries(item).map(([field, value]) => ({ field, value }))) +
      "<button onclick=\"dialogClose();location.hash='hub'\">Compare hub plans →</button>",
  );
}
function draw() {
  let canvas = $("canvas");
  if (!canvas || !staticMap) return;
  let w = canvas.clientWidth,
    h = canvas.clientHeight,
    ratio = Math.min(devicePixelRatio, 2),
    ctx = canvas.getContext("2d");
  canvas.width = w * ratio;
  canvas.height = h * ratio;
  ctx.scale(ratio, ratio);
  let scale = Math.min(w / 0.252, h / 0.180) * zoom;
  function project([lon, lat]) {
    return [
      w / 2 + (lon - 13.41) * scale + pan[0],
      h / 2 - (lat - 52.513) * scale * 1.64 + pan[1],
    ];
  }
  function line(points) {
    points.forEach((p, i) => {
      let [x, y] = project(p);
      if (i) ctx.lineTo(x, y);
      else ctx.moveTo(x, y);
    });
  }
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  const colors=["#554966","#007653","#ffce00","#9c5716","#bf3723"];
  baseMap(ctx,project,w,h);
  if(layer==="Districts")Object.values(geo.districts).forEach((g,i)=>{
    ctx.beginPath();
    for(const poly of g.type==="Polygon"?[g.coordinates]:g.coordinates)line(poly[0]);
    ctx.fillStyle=colors[i%5]+"32";ctx.fill();ctx.strokeStyle="#544936";ctx.stroke();
  });
  let data = networkData;
  if (layer === "Routes")
    data.routes.forEach((path, i) => {
      let color = colors[[0,1,3,4][Math.floor(i / 4) % 4]];
      ctx.beginPath();
      line(path);
      ctx.lineWidth = 1.7;
      ctx.strokeStyle = color + "bf";
      ctx.stroke();
    });
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  for (let [name, a, b] of [
    ["BERLIN", 13.402, 52.512],
    ["CHARLOTTENBURG", 13.315, 52.512],
    ["PRENZLAUER BERG", 13.432, 52.545],
    ["KREUZBERG", 13.404, 52.492],
    ["WEDDING", 13.352, 52.55],
    ["NEUKÖLLN", 13.449, 52.475],
    ["LICHTENBERG", 13.5, 52.514],
    ["SCHÖNEBERG", 13.335, 52.48],
    ["FRIEDRICHSHAIN", 13.46, 52.517],
    ["TEMPELHOF", 13.4, 52.466],
  ]) {
    if(w<520 && name!=='BERLIN' && zoom<1.3) continue;
    let [x, y] = project([a, b]);
    ctx.font = name === "BERLIN" ? "bold 17px Inter" : "600 10px Inter";
    ctx.strokeStyle = "#fffcf2";
    ctx.lineWidth = 4;
    ctx.strokeText(name, x, y);
    ctx.fillStyle = "#494636";
    ctx.fillText(name, x, y);
  }
  if (layer === "Routes")
    data.routes.forEach((path, i) => {
      if (i % 4 !== 0 || !path.length) return;
      let [x, y] = project(
        path[
          Math.floor(
            path.length * (0.26 + (0.54 * ((minute + i * 13) % 100)) / 100),
          )
        ],
      );
      ctx.fillStyle = colors[[0,1,3,4][Math.floor(i / 4) % 4]];
      ctx.beginPath();
      ctx.arc(x, y, 10, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#fffcf2";
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = "#fffcf2";
      ctx.fillRect(x - 6, y - 4, 7, 6);
      ctx.fillRect(x + 2, y - 2, 4, 4);
      for (let dx of [-3, 4]) {
        ctx.beginPath();
        ctx.arc(x + dx, y + 3, 1.5, 0, Math.PI * 2);
        ctx.fill();
      }
    });
  markers = [];
  for (let item of [...data.stops, ...data.hubs]) {
    let [x, y] = project([item.lon, item.lat]),
      hub = !item.plz;
    markers.push({ x, y, item });
    let color = hub
      ? colors[2]
      : layer === "Catchments"
        ? item.covered
          ? colors[1]
          : colors[4]
        : "#504339";
    if (layer === "Catchments" && !hub) {
      const radius = Math.max(5,Math.min(26,Math.sqrt(item.population)/9))*zoom;
      ctx.beginPath();
      for(let j=0;j<6;j++){
        const angle=j*Math.PI/3
        ctx.lineTo(x+radius*Math.cos(angle),y+radius*Math.sin(angle))
      }
      ctx.closePath()
      ctx.fillStyle=color+"44"
      ctx.fill()
      ctx.strokeStyle=color+"99"
      ctx.lineWidth=1
      ctx.stroke()
    }
    if (layer === "Population" && !hub) {
      let r = Math.sqrt(item.population) / 9;
      let gradient = ctx.createRadialGradient(x, y, 1, x, y, r * 1.6);
      gradient.addColorStop(0, "#ff815abf");
      gradient.addColorStop(1, "#ff576000");
      ctx.fillStyle = gradient;
      ctx.fillRect(x - 2 * r, y - 2 * r, r * 4, r * 4);
    }
    ctx.beginPath();
    ctx.arc(x, y, hub ? 13 : 3.1, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = "#fffcf2";
    ctx.lineWidth = 2;
    ctx.stroke();
    if (hub) {
      ctx.font = "bold 12px Inter";
      ctx.fillStyle = "#111827";
      ctx.fillText(data.hubs.indexOf(item) + 1, x, y);
    }
  }
  $("legend").innerHTML =
    dot(colors[2]) +
    "Hub &nbsp; " +
    (layer === "Catchments"
      ? dot(colors[1]) + "In reach &nbsp; " + dot(colors[4]) + "Outside"
      : layer === "Population"
        ? "Resident concentration"
        : layer==="Districts" ? "District boundaries" : dot("#504339") +
          "Demand point &nbsp; " +
          dot(colors[3]) +
          "Route plan");
}
function hubControls() {
  return `<div class="bar"><label><input id="anchor" type="checkbox" ${anchor ? "checked" : ""}>Keep Mitte</label><label>Goal<select id="goal"><option value="median">Travel time</option><option value="coverage">Coverage</option><option value="cost">Cost</option></select></label><label>Hubs<select id="count">${options([1, 2, 3], k)}</select></label><label>Reach<select id="reach">${options([10, 15, 20, 25, 30, 40], minutes)}</select>min</label><label>Mode<select id="vehicle">${options(["bike", "car"], vehicle)}</select></label><label>Delay<select id="delay">${options([0, 10, 20, 30, 50], stress)}</select>%</label><label><input id="closure" type="checkbox" ${closure ? "checked" : ""}>Road closure</label><button class="primary" onclick="applyPlan()">Compare plan</button></div>`;
}
function applyPlan() {
  anchor = $("anchor").checked;
  mode = $("goal").value;
  k = +$("count").value;
  minutes = +$("reach").value;
  vehicle = $("vehicle").value;
  stress = +$("delay").value;
  closure = $("closure").checked;
  render();
}
function hubView(d) {
  return (
    title("Hub strategy") +
    hubControls() +
    stats({
      "Within reach": d.coverage + "%",
      "Weighted travel": d.travel_minutes + " min",
      "Daily margin": (d.margin_eur<0?"−€":"€") + num(Math.abs(d.margin_eur)),
      "Break-even / order": "€" + num(d.break_even_eur),
    }) +
    `<div class="split"><div class="card">${mapCard("Service allocation")}</div><div class="card pad"><h3>${d.hubs.map((h) => esc(h.name)).join(" + ")}</h3><p>${num(d.population)} residents represented · ${num(d.orders)} modeled daily orders</p>${d.hubs.map((h, i) => `<button class="event" onclick="showPlace(networkData.hubs[${i}])">${i + 1}. ${esc(h.name)} · ${num(h.orders)} orders</button>`).join("")}<p>Road distance averages ${d.distance_km} km against ${d.direct_km} km direct. The comparison heuristic takes ${d.heuristic_minutes} minutes.</p><div class="note">Break-even requires €${d.break_even_eur} per order before network cost. At 20% lower demand, daily contribution reaches ${d.low_margin_eur<0?"−€":"€"}${num(Math.abs(d.low_margin_eur))}. ${d.low_margin_eur > 0 ? "Check lease terms before a pilot." : "Review fixed cost before committing."}</div></div></div>` +
    head("Dispatch points · modeled catchments") +
    table(d.stops)
  );
}
