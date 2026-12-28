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
    '<h3>About Knoten</h3><p>I built this independent project to explore where German delivery teams should add capacity, change pricing or open a hub.</p><p>Orders, dispatch events and commercial outcomes are synthetic. I combined them with public Berlin roads, boundaries, rainfall and population records. Routes show planning examples. The selected replay day uses UTC.</p><a href="#catalog" onclick="dialogClose()">Explore sources</a>',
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
    '<h3>Choose a decision</h3><p>Follow the evidence through the platform.</p><label class="tour-duration">Tour length<select id="length">' +
      options(["60 seconds", "5 minutes", "Technical deep dive"]) +
      '</select></label><div class="tour-choices">' +
      journeys
        .map(
          ([n, q], i) =>
            `<button class="tour-choice" onclick="start(${i})"><span><strong>${q}</strong><small>${n}</small></span>${icon("arrow-right")}</button>`,
        )
        .join("") + "</div>",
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
let replayDates, replayDay = "2026-11-30", comparisonMode = "week", customDay = "2026-11-23";
const shortDate = new Intl.DateTimeFormat("en-GB", {day:"numeric", month:"short", year:"numeric", timeZone:"UTC"});
const dateLabel = day => shortDate.format(new Date(day));
function daysEarlier(day, count) {
  const at = new Date(day);
  at.setUTCDate(at.getUTCDate() - count);
  return at.toISOString().slice(0, 10);
}
function comparisonDay() {
  return comparisonMode === "custom" ? customDay : daysEarlier(replayDay, comparisonMode === "day" ? 1 : 7);
}
function setReplayDates(form) {
  const {day, compare, custom} = form.elements;
  if (!day.value || !form.checkValidity()) return;
  replayDay = day.value;
  comparisonMode = compare.value;
  if (comparisonDay() < replayDates.first) comparisonMode = "custom";
  if (custom) customDay = custom.value || replayDates.first;
  if (customDay >= replayDay) customDay = daysEarlier(replayDay, 1);
  playing = false;
  render();
}
function playback() {
  const day = replayDates.public
    ? `<select name="day">${Object.entries(replayDates.public).map(([value,label]) =>
        `<option value="${value}" ${value === replayDay ? "selected" : ""}>${dateLabel(value)} · ${esc(label)}</option>`).join("")}</select>`
    : `<input name="day" type="date" min="${daysEarlier(replayDates.first,-1)}" max="${replayDates.last}" value="${replayDay}" required>`;
  const modes = [["week","Same weekday last week"],["day","Previous day"]];
  if (!replayDates.public) modes.push(["custom","Choose a date"]);
  const custom = comparisonMode === "custom"
    ? `<label>Comparison date<input name="custom" type="date" min="${replayDates.first}" max="${daysEarlier(replayDay,1)}" value="${customDay}" required></label>`
    : "";
  return `<div class="card replay-controls">
    <form class="replay-dates" onchange="setReplayDates(this)" onsubmit="return false">
      <label>Replay day${day}</label>
      <label>Compare with<select name="compare">${modes.map(([value,label]) =>
        `<option value="${value}" ${value === comparisonMode ? "selected" : ""}>${label}</option>`).join("")}</select></label>
      ${custom}
    </form>
    <div class="replay-clock">
      <span class="pill">${icon("clock-3")}${clock(minute)} UTC</span>
      <input aria-label="Replay time in UTC" aria-valuetext="${clock(minute)} UTC" type="range" min="0" max="1439" value="${minute}" oninput="this.setAttribute('aria-valuetext',clock(+this.value)+' UTC')" onchange="minute=+this.value;render()">
      <button onclick="if (!playing && minute >= ${replayDates.public ? 1425 : 1439}) minute=0;playing=!playing;render()">${icon(playing ? "pause" : "play")}${playing ? "Pause" : "Replay"}</button>
    </div>
    <small>Comparing the same time on ${dateLabel(comparisonDay())}</small>
  </div>`;
}
function overview(d) {
  let m = d.metrics,
    [total, rate, failed, margin] = d.current;
  let delta = rate - d.prior[1];
  const referenceLabel = dateLabel(comparisonDay());
  let top = title(page === "home" ? "Operations overview" : pages[page][0]) + playback();
  if (page === "quality")
    return (
      top +
      stats({
        "Unique receipts": m.processed,
        "Retries removed": m.retries,
        "Over 5 min late": m.late_events,
        "P95 latency": m.p95 == null ? "—" : m.p95 + " min",
      }) +
      '<div class="card">' +
      head("Event receipts · minutes after midnight") +
      table(d.activity) +
      "</div>"
    );
  if (page === "incident") {
    let lead = d.evidence.find(row => row.dimension === "zone" && row.reference === "same slice" && row.excess > 0);
    return (
      top +
      (lead
        ? `<div class="note"><b>Zone ${esc(lead.slice)} · ${lead.excess} more late or cancelled orders than expected</b><br>Check dispatch waits and rider availability against ${referenceLabel}.<br>${city} · Wartezeiten und verfügbare Kuriere prüfen.</div>`
        : "") +
      '<div class="card">' +
      head(
        "Evening comparison · 16:00–20:00 UTC",
        '<select aria-label="Evidence dimension" onchange="filterEvidence(this.value)">' +
          options(["All", ...new Set(d.evidence.map((r) => r.dimension))]) +
          "</select>",
      ) +
      '<div id="evidence">' +
      table(d.evidence) +
      "</div></div><p>Approximate 95% ranges in percentage points. Breakdowns overlap. Check the reference group before attributing a cause.</p>" +
      '<div class="card">' + head("Incident history by order hour") +
      '<p class="pad">Share of delivered or cancelled orders that were late or cancelled at the replay time. Hours are in UTC.</p>' +
      table(d.failure_trend.map(row => ({hour:row.hour, outcomes:row.outcomes,
        [dateLabel(replayDay)]:row.selected_pct == null ? "—" : row.selected_pct + "%",
        [referenceLabel]:row.comparison_pct == null ? "—" : row.comparison_pct + "%"}))) + "</div>"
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
        total && d.prior[0] ? (delta >= 0 ? "+" : "") + delta.toFixed(1) + " pp vs " + referenceLabel : "Waiting for comparable outcomes",
        "Late or cancelled",
        "Latest shift reports",
      ],
    ) +
    `<div class="split"><div class="card">${city === "Berlin" ? mapCard("Delivery network") : head(city + " · orders by hour") + chart(d.trend.map(([label, value, actual]) => ({ label, value, actual })))}</div><div class="card">${head("Recent activity", '<button class="flat" onclick="allEvents()">View all →</button>')}<div class="activity">${eventRows(d.activity.slice(0, 10))}</div></div></div>
<div class="bottom"><div class="card">${head("Closed orders by placement hour", dot(colors[1]) + dateLabel(replayDay) + " " + dot(colors[0]) + referenceLabel)}<div class="pad">${chart(d.trend.map(([h, value, actual]) => ({ label: h + ":00", value, actual })))}</div></div>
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
