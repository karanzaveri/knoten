const $ = (id) => document.getElementById(id),
  W = $("workspace"),
  pages = {
    start: ["Overview","waypoints"],
    dispatch: ["Courier simulation","bike"],
    research: ["Research lab","microscope"],
    home: ["Command centre", "layout-dashboard"],
    live: ["Live operations", "radio"],
    incident: ["Incident review", "siren"],
    market: ["Market intelligence", "map"],
    network: ["Delivery network", "route"],
    hub: ["Hub optimizer", "warehouse"],
    twin: ["Digital twin", "sliders-horizontal"],
    forecast: ["Forecasting", "chart-spline"],
    commercial: ["Unit economics", "wallet"],
    policy: ["Policy optimizer", "scale"],
    causal: ["Experiment lab", "flask-conical"],
    customer: ["Customers", "users"],
    assistant: ["Analytics assistant", "messages-square"],
    quality: ["Observability", "activity"],
    catalog: ["Source catalogue", "database"],
    architecture: ["Architecture", "workflow"],
  };
const icon = (n) => `<i data-lucide="${n}"></i>`,
  esc = (s) =>
    String(s ?? "—")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
const num = (n) =>
  typeof n == "number"
    ? n.toLocaleString("en-GB", { maximumFractionDigits: 2 })
    : esc(n);
const colors = ["var(--series)", "var(--success)", "var(--amber)", "var(--extra)", "var(--warn)"];
const dot = (c) => `<span class="dot" style="--c:${c}"></span>`;
const head = (name, action = "") =>
  `<div class="cardhead"><h2>${esc(name)}</h2><div class="grow"></div>${action}</div>`;
const title = (name, actions = "") =>
  `<div class="title"><h1>${esc(name)}</h1><div class="grow"></div>${actions}</div>`;
const table = (rows) =>
  !rows?.length
    ? '<div class="pad">No matching records for this selection.</div>'
    : `<div class="scroll"><table><thead><tr>${Object.keys(rows[0])
        .map((k) => "<th>" + esc(k.replaceAll("_", " ")) + "</th>")
        .join("")}</tr></thead><tbody>${rows
        .map(
          (r) =>
            "<tr>" +
            Object.keys(rows[0])
              .map((k) => "<td>" + num(r[k]) + "</td>")
              .join("") +
            "</tr>",
        )
        .join("")}</tbody></table></div>`;
const stats = (
  obj,
  sub = [],
  icons = ["package", "timer", "triangle-alert", "bike"],
) =>
  '<div class="stats">' +
  Object.entries(obj)
    .map(
      ([label, v], i) =>
        `<div class="card stat"><div class="ico" style="--c:${colors[i % 5]}">${icon(icons[i % 4])}</div><div><span>${esc(label)}</span><b>${num(v)}</b><small>${esc(sub[i] || "")}</small></div></div>`,
    )
    .join("") +
  "</div>";
function dialog(content) {
  $("detail").innerHTML = content;
  if (!$("dialog").open) $("dialog").showModal();
  lucide.createIcons();
}
function options(values, sel) {
  return values
    .map((x) => `<option ${x == sel ? "selected" : ""}>${esc(x)}</option>`)
    .join("");
}
async function get(path) {
  if(window.frozen)return frozen(path)
  let result = await fetch(path);
  if (!result.ok) throw Error(path);
  return result.json();
}
let page,
  city,
  selectedCity = $("city").value,
  minute = 1170,
  playing = false,
  timer,
  stress = 0,
  version = 0,
  staticMap,
  geo,
  journey;
const nav = $("nav");
const groups = [
  ["Operations", ["home","dispatch","live","incident","quality"]],
  ["Planning", ["forecast","twin","hub","network","policy"]],
  ["Business", ["market","commercial","causal","customer"]],
  ["Research", ["assistant","research","catalog","architecture"]]
];
const navLink = key => `<a href="#${key}" aria-label="${pages[key][0]}" title="${pages[key][0]}">${icon(pages[key][1])}${pages[key][0]}</a>`;
nav.innerHTML = navLink("start") + groups.map(([label, keys]) =>
  `<div class="section-label">${label}</div>${keys.map(navLink).join("")}`
).join("");
const desktopNav = matchMedia("(min-width:1081px)");
function syncMenu() {
  const expanded = desktopNav.matches && !document.body.classList.contains("landing")
    ? !document.body.classList.contains("compact") : nav.classList.contains("open");
  $("menu").setAttribute("aria-expanded", String(expanded));
}
const menuState = new MutationObserver(syncMenu);
for (const el of [nav, document.body]) menuState.observe(el, {attributes:true, attributeFilter:["class"]});
desktopNav.addEventListener("change", syncMenu);
syncMenu();
$("menu").onclick = () => {
  if (page === "start" || innerWidth <= 1080) nav.classList.toggle("open");
  else document.body.classList.toggle("compact");
};
nav.onclick = () => nav.classList.remove("open");
document.addEventListener("keydown", event => {
  if (event.key === "Escape") nav.classList.remove("open");
});
$("city").onchange = (event) => {
  selectedCity = event.target.value;
  if (berlinOnlyPages.includes(page)) {
    location.hash = "home";
    return;
  }
  render();
};
$("about").onclick = () =>
  dialog(
    '<h3>About Knoten</h3><p>I built this independent project to explore where German delivery teams should add capacity, change pricing or open a hub.</p><p>Orders, dispatch events and commercial outcomes are synthetic. I combined them with public Berlin roads, boundaries, rainfall and population records. Routes show planning examples. The replay clock follows 30 November 2026 in UTC.</p><a href="#catalog" onclick="dialogClose()">Explore sources</a>',
  );
function dialogClose() {
  $("dialog").close();
}
const journeys = [
  [
    "Delivery Hero / Wolt",
    "Where did dispatch slow down?",
    "live",
    "incident",
    "causal",
  ],
  [
    "Zalando",
    "Did the voucher pay for itself?",
    "commercial",
    "customer",
    "causal",
  ],
  ["Flink", "Where should the next hub open?", "market", "hub", "network"],
  [
    "Just Eat Takeaway",
    "Can operations trust the dispatch alert?",
    "live",
    "quality",
    "incident",
  ],
  [
    "HelloFresh",
    "How many couriers cover a surge?",
    "forecast",
    "twin",
    "policy",
  ],
  [
    "DHL / Amazon Logistics",
    "What changes when a road closes?",
    "network",
    "hub",
    "twin",
  ],
];
$("tour").onclick = () =>
  dialog(
    '<h3>Choose a decision</h3><p>Follow the evidence through the platform.</p><select id="length">' +
      options(["60 seconds", "5 minutes", "Technical deep dive"]) +
      "</select>" +
      journeys
        .map(
          ([n, q], i) =>
            `<button class="event" onclick="start(${i})"><div>${n}<small>${q}</small></div></button>`,
        )
        .join(""),
  );
function start(i) {
  let [label, goal, ...steps] = journeys[i],
    level = $("length").selectedIndex;
  if (level) steps.push("policy", "catalog");
  if (level === 2) steps.push("quality", "architecture");
  journey = { label, goal, steps, index: 0 };
  dialogClose();
  advance(0);
}
function advance(n) {
  let j = journey;
  j.index += n;
  if (j.index >= j.steps.length) {
    journey = null;
    $("guide").innerHTML = "";
    return;
  }
  let key = j.steps[j.index];
  const task={
    live:"Replay the evening peak and open a receipt to check delivery lag.",
    incident:"Compare the dispatch outage with road incidents. Check the reference group.",
    causal:"Increase spillover and watch the effect estimate move away from its known value.",
    commercial:"Compare contribution and repeat rate across the nondominated plans.",
    customer:"Raise acquisition cost and check which buyer cohorts still pay back.",
    market:"Compare population density and income vintages before choosing a service area.",
    hub:"Keep Mitte open. Compare one hub with two and check the break-even value.",
    network:"Select a demand point, then switch to the population layer.",
    quality:"Compare delayed receipts with duplicates removed before counting orders.",
    forecast:"Raise demand by 20% and check whether the uncertainty bands still cover it.",
    twin:"Compare a staffing increase with opening a second hub under the same demand shock.",
    policy:"Check the change in repeat purchase before adopting the most profitable fee.",
    catalog:"Open a source record and check the reference year and reuse terms.",
    architecture:"Trace the decision back to its inputs and review the model assumptions."
  }
  $("guide").innerHTML =
    `<div class="row"><b>${j.label} · ${j.index + 1}/${j.steps.length}</b> ${j.goal}<div class="grow"></div><button onclick="advance(1)">${j.steps[j.index + 1] ? pages[j.steps[j.index + 1]][0] + " →" : "Finish"}</button><button onclick="advance(100)">Exit</button></div>`;
  const instruction=document.createElement("p")
  instruction.textContent=task[key]
  $("guide").append(instruction)
  location.hash = key;
}
function chart(rows, bands = false) {
  let min = Math.min(0, ...rows.map((r) => r.low ?? r.value)),
    max = Math.max(
      1,
      ...rows.map((r) => Math.max(r.high ?? r.value, r.actual ?? 0)),
    );
  let X = (i) => 42 + (i * 535) / Math.max(1, rows.length - 1),
    Y = (y) => 175 - (150 * (y - min)) / (max - min);
  let points = (k) => rows.map((r, i) => X(i) + "," + Y(r[k])).join(" ");
  let html =
    '<svg class="chart" viewBox="0 0 600 210" role="img" aria-label="Trend chart">';
  for (let i = 0; i < 5; i++) {
    let v = min + ((max - min) * i) / 4;
    html += `<path d="M42 ${Y(v)}H580" stroke="var(--line)"/><text x="1" y="${Y(v) + 4}" fill="var(--muted)" font-size="12">${num(+v.toFixed(1))}</text>`;
  }
  if (bands && rows[0].low != null)
    html += `<polygon points="${points("high")} ${points("low").split(" ").reverse().join(" ")}" fill="var(--plot)" opacity=".12"/>`;
  for (let k of ["actual", "value"])
    if (rows[0][k] != null)
      html += `<polyline fill="none" class="${k}" stroke="${k === "actual" ? "var(--series)" : "var(--plot)"}" stroke-width="2.8" points="${points(k)}"/>`;
  rows.forEach((r, i) => {
    html += `<circle cx="${X(i)}" cy="${Y(r.value)}" r="3" fill="var(--plot)"><title>${esc(r.label)} · ${num(r.value)}</title></circle>`;
    if (i % Math.ceil(rows.length / 6) == 0)
      html += `<text x="${X(i)}" y="199" text-anchor="middle" fill="var(--muted)" font-size="12">${esc(String(r.label).slice(-10))}</text>`;
  });
  const values = rows.map(r => [r.label, r.value, r.actual, r.low, r.high]);
  return `<div class="plot" data-values="${esc(JSON.stringify(values))}">
    ${html}<line class="cross" y1="24" y2="175" stroke="var(--muted)" stroke-dasharray="3 4" visibility="hidden"/></svg>
    <input class="probe" type="range" min="0" max="${rows.length - 1}" value="0" aria-label="Inspect chart by period">
    <output hidden></output>
  </div>`;
}
function eventRows(items) {
  return items
    .map((r) => {
      let [sym, c] = {
        Delivered: ["check-check", 1],
        Dispatched: ["bike", 0],
        Cancelled: ["x", 4],
        Prepared: ["package-check", 2],
        Placed: ["shopping-bag", 3],
      }[r.event];
      return `<button class="event" onclick="dialog('<h3>Order #${r.id}</h3><p>${r.event} · zone ${r.zone} · ${r.lag} min receipt delay</p>')"><div class="ico" style="--c:${colors[c]}">${icon(sym)}</div><div>Order #${r.id}<small class="event-name" style="--event-color:${colors[c]}">${r.event}</small></div><div class="grow"></div><small>${clock(r.received)}</small></button>`;
    })
    .join("");
}
const clock = (m) =>
  String(Math.floor(m / 60)).padStart(2, "0") +
  ":" +
  String(m % 60).padStart(2, "0");
function playback() {
  return `<span class="pill">${dot(colors[1])}30 Nov · ${clock(minute)} UTC</span><input aria-label="Replay minute" type="range" min="900" max="1439" value="${minute}" onchange="minute=+this.value;render()"><button onclick="playing=!playing;render()">${icon(playing ? "pause" : "play")}${playing ? "Pause" : "Replay"}</button>`;
}
function overview(d) {
  let m = d.metrics,
    [total, rate, failed, margin] = d.current;
  let delta = rate - d.prior[1];
  let top = title(
    page === "home" ? "Operations overview" : pages[page][0],
    playback(),
  );
  if (page === "quality")
    return (
      top +
      stats({
        "Unique receipts": m.processed,
        "Retries removed": m.retries,
        "Over 5 min late": m.late_events,
        "P95 latency": m.p95 + " min",
      }) +
      '<div class="card">' +
      head("Event receipts · minutes after midnight") +
      table(d.activity) +
      "</div>"
    );
  if (page === "incident") {
    let lead = d.evidence[0];
    return (
      top +
      (lead
        ? `<div class="note"><b>${esc(lead.slice)} · ${lead.excess} excess failures</b><br>Check dispatch waits and supply against last Monday. At the reference margin per order the difference would be €${num(-lead.margin_change)}. Recheck late and cancelled orders after the next shift.<br>${city} · Wartezeiten und Schichtbesetzung prüfen. Verspätungen und Stornierungen nach der nächsten Schicht vergleichen.</div>`
        : "") +
      '<div class="card">' +
      head(
        "Evening comparison · 16:00–20:00",
        '<select aria-label="Evidence dimension" onchange="filterEvidence(this.value)">' +
          options(["All", ...new Set(d.evidence.map((r) => r.dimension))]) +
          "</select>",
      ) +
      '<div id="evidence">' +
      table(d.evidence) +
      "</div></div><p>Approximate 95% ranges in percentage points. Breakdowns overlap. Check the reference group before attributing a cause.</p>"
    );
  }
  const statuses = [
    ["On time", colors[1]], ["Late", "var(--late)"],
    ["Cancelled", colors[4]], ["Active", colors[0]],
  ];
  const orders = d.status.reduce((sum, count) => sum + count, 0);
  let angle = 0;
  const segments = d.status.flatMap((count, i) => {
    if (!count) return [];
    const start = angle;
    angle += 360 * count / orders;
    return [`${statuses[i][1]} ${start}deg ${angle}deg`];
  });
  const fill = orders ? `conic-gradient(${segments.join(",")})` : "var(--line)";
  const ring = `<div class="ring" style="background:${fill}"><div><b>${num(orders)}</b><small>Orders</small></div></div>`;
  return (
    top +
    stats(
      {
        "Active orders": m.open,
        "On time": rate + "%",
        Exceptions: failed,
        "Couriers on shift": m.staff,
      },
      [
        "Across both zones",
        (delta >= 0 ? "+" : "") + delta.toFixed(1) + " pp vs last Monday",
        "Late or cancelled",
        "Latest shift reports",
      ],
    ) +
    `<div class="split"><div class="card">${city === "Berlin" ? mapCard("Delivery network") : head(city + " · orders by hour") + chart(d.trend.map(([label, value, actual]) => ({ label, value, actual })))}</div><div class="card">${head("Recent activity", '<button class="flat" onclick="allEvents()">View all →</button>')}<div class="activity">${eventRows(d.activity.slice(0, 10))}</div></div></div>
<div class="bottom"><div class="card">${head("Closed orders by placement hour", dot(colors[1]) + "Today " + dot(colors[0]) + "Last Monday")}<div class="pad">${chart(d.trend.map(([h, value, actual]) => ({ label: h + ":00", value, actual })))}</div></div>
<div class="card status-card">${head("Delivery status")}<div class="row pad">${ring}<div class="grow">${statuses.map(([l, color], i) => `<div class="row status-item">${dot(color)}${l}<div class="grow"></div>${num(d.status[i])}</div>`).join("")}</div></div></div>
<div class="card">${head("Exception context", '<a href="#incident">Inspect →</a>')}<div class="pad">${Object.entries(
      d.causes,
    )
      .map(
        ([k, v], i) =>
          `<div class="row">${k}<div class="grow"></div>${v}</div><div class="track"><div style="width:${(100 * v) / Math.max(1, failed)}%;--c:${colors[(i + 2) % colors.length]}"></div></div>`,
      )
      .join(
        "",
      )}<small>€${num(margin)} contribution before staffing</small></div></div></div>`
  );
}
let current;
function allEvents() {
  dialog("<h3>Latest 40 receipts</h3>" + eventRows(current.activity));
}
function filterEvidence(v) {
  $("evidence").innerHTML = table(
    current.evidence.filter((r) => v === "All" || r.dimension === v),
  );
}
