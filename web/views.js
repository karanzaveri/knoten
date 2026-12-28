const berlinOnlyPages = ["hub", "network", "assistant", "dispatch", "start", "research"];
function lab(d) {
  let control =
    page === "customer"
      ? "Acquisition cost (€)"
      : page === "causal"
        ? "Spillover (%)"
        : "Demand uplift (%)";
  return (
    title(
      d.title,
      `<label>${control}<select onchange="stress=+this.value;render()">${options([0, 5, 10, 15, 20, 30, 40, 50], stress)}</select></label>`,
    ) +
    stats(d.metrics) +
    `<div class="note">${esc(d.insight)}</div>` +
    (d.series?.length
      ? `<div class="card">${head(page === "forecast" ? "30 November · hourly orders" : page === "causal" ? "Gap around opening" : "Hourly impact", dot(colors[1]) + (page === "forecast" ? "Forecast &nbsp; " + dot(colors[0]) + "Actual" : "Estimate"))}<div style="max-width:900px;margin:auto">${chart(d.series, true)}</div></div>`
      : "") +
    `<div class="card">${head("Scenario comparison")}${table(d.rows)}</div>${d.plans ? table(d.plans) : ""}<div class="pad muted">${esc(d.notes)}</div>`
  );
}
function market(rows) {
  let r = rows.find((x) => x.city === city);
  return (
    title(city + " market profile") +
    stats(
      {
        Residents: r.population,
        "People / km²": r.density,
        "Single households": r.single_pct + "%",
        "Inbound commuters": r.commuters,
      },
      ["2025", "2024", "2021", "2018"],
    ) +
    '<div class="note">Compare cities on the same indicator and year. I use density to shortlist areas, then check actual road access in the <a href="#hub">Berlin hub planner</a>.</div><div class="card">' +
    head("Eurostat · city indicators") +
    table(rows) +
    '</div><p>Median age 2025 · households and children 2021 · income 2019 · jobs 2024 · bike share 2016. <a href="#catalog">See source definitions</a></p>'
  );
}
function catalogue(rows) {
  return (
    title(
      "Public data catalogue",
      '<input type="search" aria-label="Filter sources" placeholder="Search sources" oninput="searchSources(this.value)">',
    ) +
    '<div class="grid">' +
    rows
      .map(
        (r) =>
          `<article class="card pad"><small>${esc(r.publisher)} · ${esc(r.classification)}</small><h2>${esc(r.name)}</h2><p>${esc(r.notes)}</p><p>${esc(r.coverage)} · ${esc(r.grain)}</p><details><summary>Version and quality</summary><p>Retrieved ${esc(r.retrieved)} · ${esc(r.version)}</p>${r.source_cells ? num(r.missing_cells) + " missing cells / " + num(r.source_cells) : ""}</details><p>${esc(r.license)}</p><a target="_blank" rel="noopener" href="${esc(r.url)}">Publisher record ↗</a></article>`,
      )
      .join("") +
    '</div><p id="missing" hidden>No matching sources. Try Berlin or Eurostat.</p>'
  );
}
function searchSources(q) {
  let count = 0;
  document.querySelectorAll("article").forEach((a) => {
    a.hidden = !a.textContent.toLowerCase().includes(q.toLowerCase());
    if (!a.hidden) count++;
  });
  $("missing").hidden = !!count;
}
async function question(q) {
  $("query").value = q;
  let d = await get("/api/ask?q=" + encodeURIComponent(q));
  $("answer").innerHTML =
    `<h3>${esc(d.answer)}</h3>${d.sql ? "<p>Berlin · six-week operations mart · " + d.ms + " ms · €0 inference cost</p><code>" + esc(d.sql) + "</code>" : ""}`;
}
function assistant() {
  return (
    title("Ask the Berlin warehouse") +
    `<div class="card pad"><h3>Which number do you need?</h3><form class="bar" onsubmit="event.preventDefault();question($('query').value)"><input id="query" class="grow" maxlength="90" required aria-label="Ask a Berlin question" placeholder="How many orders in Berlin?"><button class="primary">Ask</button></form><div class="row">${["How many orders in Berlin?", "Wie hoch war der Deckungsbeitrag?", "Voucher leakage", "SLA costs"].map((q) => `<button onclick="question(this.innerText)">${q}</button>`).join("")}</div><div class="note" id="answer" aria-live="polite">English or German · four approved metrics · read-only queries</div></div>`
  );
}
const cards = [
  [
    "Public observations",
    "Eurostat indicators, Berlin roads and population, DWD precipitation. Source vintages vary by indicator.",
    "catalog",
  ],
  [
    "Network model",
    "Population-weighted road paths → assigned stops → capacity-constrained facilities. Compare modeled reach against contribution.",
    "hub",
  ],
  [
    "Operations",
    "Monthly Parquet partitions → DuckDB → event-time replay. Duplicate receipts collapse by key. Business time determines latest state.",
    "quality",
  ],
  [
    "Forecasting",
    "Hourly zone series → three rolling origins → Poisson boosting. Historical calibration determines prediction bands.",
    "forecast",
  ],
  [
    "Decision model",
    "Scenario demand → queues → integer policy choice. Compare contribution, repeat and on-time outcomes on independent draws.",
    "policy",
  ],
  [
    "Commercial ledger",
    "Webhook validation → dbt quarantine → order, voucher and customer marts. Replay and trial populations are separate.",
    "commercial",
  ],
  [
    "Experiments",
    "Random assignment → eligible-customer outcomes → effect and uncertainty. Stress spillover and carryover to check identification.",
    "causal",
  ],
  [
    "Evidence classes",
    "City records are observed. Coverage is derived from public geography. Orders and receipts are synthetic. Scenario elasticities, costs and potential demand are assumptions.",
    "market",
  ],
];
async function render() {
  clearTimeout(timer);
  const ticket = ++version;
  let next = location.hash.slice(1);
  if (!Object.hasOwn(pages, next)) next = "start";
  cancelAnimationFrame(animation)
  document.body.classList.toggle("landing",next==="start")
  if (next !== page) {
    playing = false;
    stress = 0;
    layer = next === "hub" ? "Catchments" : "Routes";
    zoom = 1;
    pan = [0, 0];
  }
  const changedView = next !== page;
  page = next;
  document.body.dataset.view = page;
  if (changedView) nav.classList.remove("open");
  const berlinOnly = berlinOnlyPages.includes(page);
  city = berlinOnly ? "Berlin" : selectedCity;
  $("city").value = city;
  $("city").title = berlinOnly
    ? "This view covers Berlin. Select another city to open its command centre."
    : "Select a city";
  nav
    .querySelectorAll("a")
    .forEach((a) => a.classList.toggle("active", a.hash === "#" + page));
  disposeStory();
  W.classList.add("busy");
  try {
    let output, data;
    if(["start","dispatch","research"].includes(page)){
      output=await researchView(page)
    }else if (["home", "live", "incident", "quality"].includes(page)) {
      replayDates ??= await get("/api/replay-dates");
      if (ticket !== version) return;
      const d = await get("/api/ops?" + new URLSearchParams({
        city, minute, date: replayDay, reference: comparisonDay()
      }));
      if (ticket !== version) return;
      current = d;
      output = overview(d);
      if(page==="live"){
        output+=`<div class="card">${head("Receipt inspector",'<select id="type" aria-label="Filter event type" onchange="inspectReceipts(this.value)">'+options(["All events",...new Set(d.activity.map(r=>r.event))],eventType)+'</select>')}<div id="receipts"></div></div>`
      }
    } else if (page === "hub") {
      data = await get(
        `/api/${anchor ? "expansion" : "hub"}?mode=${mode}&k=${k}&minutes=${minutes}&vehicle=${vehicle}&closure=${+closure}&stress=${stress}`,
      );
      output = hubView(data);
    } else if (page === "network")
      output =
        title(
          "Berlin delivery network",
          '<a href="#hub">Optimize hub locations →</a>',
        ) +
        '<div class="card">' +
        mapCard("Route explorer", true) +
        "</div><p>Zoom and drag to explore. Select a hub or demand point for its postcode and route details.</p>";
    else if (page === "catalog")
      output = catalogue([
        ...(await get("/catalog.json")),
        ...(await get("/roads.json")),
      ]);
    else if (page === "market") {
      audit=await get("/audit.json")
      output = market(await get("/cities.json"))+populationAudit();
    }
    else if (page === "architecture")
      output =
        title("Architecture & model cards") +
        '<div class="grid">' +
        cards
          .map(
            ([name, body, path]) =>
              `<div class="card pad"><h3>${name}</h3><p>${body}</p><a href="#${path}">${pages[path][0]} →</a></div>`,
          )
          .join("") +
        "</div>";
    else if (page === "assistant") output = await investigations()+assistant();
    else
      output = lab(
        await get("/api/" + page + "?city=" + city + "&stress=" + stress),
      );
    if (ticket !== version) return;
    W.innerHTML = output;
    if (page !== "start") {
      const area = groups.find(([, keys]) => keys.includes(page))[0];
      const heading = W.querySelector(".title h1");
      heading?.insertAdjacentHTML("beforebegin", `<span class="context">${area} / ${["catalog","architecture","research"].includes(page) ? "Knoten" : city}</span>`);
      if (changedView && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
        gsap.from(W.querySelectorAll(".title, .stats, .split, .grid, #workspace > .card"), {
          y: 6, opacity: 0, duration: .25, stagger: .04, clearProps:"transform,opacity"
        });
      }
    }
    if(page==="assistant")showEvidence(investigationCards[0])
    if(page==="dispatch"||page==="start")runAnimation()
    if(page==="start")mountStory()
    if(page==="live")inspectReceipts($("type").value)
    for(const element of W.querySelectorAll(".stat b")){
      if(/^(?:€[-−]|[-−]€)/.test(element.textContent))element.classList.add("loss");
    }
    for(const field of W.querySelectorAll("select")){
      if(field.options.length===1){field.disabled=true;field.title="Fixed for this scenario"}
    }
    sortable();
    lucide.createIcons();
    if ($("goal")) $("goal").value = mode;
    if ($("canvas")) {
      if (!staticMap)
        [staticMap, geo] = await Promise.all([
          get("/map.json"),
          get("/geo.json"),
        ]);
      if (ticket !== version) return;
      await loadLand();
      if(ticket!==version)return;
      mountMap(data || staticMap);
    }
    if (playing && minute < 1439)
      timer = setTimeout(() => {
        minute = Math.min(1439, minute + 5);
        render();
      }, 1800);
  } catch (err) {
    console.error(err);
    if (ticket === version)
      W.innerHTML =
        '<div class="note">This view could not load. <button onclick="render()">Retry</button></div>';
  } finally {
    if (ticket === version) W.classList.remove("busy");
  }
}
window.onhashchange = () => {
  window.scrollTo(0, 0);
  render();
};
let eventType="All events"
function inspectReceipts(type){
  eventType=type
  $("receipts").innerHTML=table(current.activity.filter(r=>type==="All events"||r.event===type).map(r=>({
    order:r.id,stage:r.event,zone:r.zone,occurred_utc:clock(r.received-r.lag),received_utc:clock(r.received),lag_min:r.lag
  })))
}
render();
