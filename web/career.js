const careerCases = [
  ["Delivery Hero","Trust the margin before changing a fee","quality","dbt_project","Reconcile replayed events to a one-row-per-order margin ledger.","Use an order spine and aggregate each child table before joining.","Test uniqueness and reconciliation separately. A balanced total can still hide duplicate keys.","SQL","What protects order contribution from ticket fanout?",["Aggregate tickets by order before joining","Use DISTINCT on the final margin totals","Keep only orders with tickets"],"SELECT order_id, count(*) AS tickets FROM support_tickets GROUP BY order_id. LEFT JOIN the result onto the order spine."],
  ["Zalando","Decide whether a voucher earns its keep","commercial","docs/case.md","Compare contribution per assigned customer across treatment and control.","Estimate intention-to-treat. Retain the assigned population, including zero-order customers.","Random assignment identifies ITT under stable assignment and comparable follow-up. CUPED needs a pre-treatment predictor.","A/B testing","Which denominator belongs in the rollout decision?",["All eligible assigned customers","Voucher redeemers only","Customers who purchased twice"],"The offer increased repeat purchase by 4.35 pp and reduced 28-day contribution by €0.92 per eligible customer. Use contribution as the primary decision metric."],
  ["Wolt","Choose a dispatch policy at peak","dispatch","dispatch/README.md","Replay the same shifts under five dispatch rules.","Pair the observations by seed and compare policy differences within each shift.","Pairing removes common shift variation. Generalization depends on whether the simulated demand, fleet and travel regimes span deployment conditions.","Operations","What is the right unit for the paired comparison?",["One shift and seed","Each courier trip independently","The five policy means"],"For each seed compute batch margin minus nearest-first margin. Average the differences and estimate uncertainty across shifts."],
  ["Just Eat Takeaway","Design an experiment with a shared courier pool","causal","labs/README.md","A dispatch rule can affect untreated customers through queues.","Randomize service areas or time blocks and allow a washout between policies.","Interference, time effects and carryover can bias individual or switchback estimates. Analyze the randomized units and cluster uncertainty accordingly.","Causal inference","What should you do when both groups share the same courier pool?",["Test zone or time-block assignment with washout","Use individual randomization and ignore shared capacity","Remove late orders from the outcome"],"Choose blocks that contain the assignment mechanism. Inspect pre-period balance and test sensitivity to adjacent blocks and washout length."],
  ["HelloFresh","Forecast demand ahead of capacity decisions","forecast","forecast.py","Measure demand errors on future periods using a seasonal baseline.","Use rolling forecast origins. Compute WAPE as total absolute error divided by total actual demand.","Calibrate intervals on prior residuals, score by city and inspect coverage alongside interval width. Future observed weather can leak information.","Forecasting","Which evaluation matches a forecast issued before the weekend?",["Train on data available at the forecast origin","Randomly split individual orders","Use actual weekend weather for training and scoring"],"Roll the origin forward and recompute historical features for each fold. Compare to the previous-week baseline. Report WAPE only where total actual demand is positive."],
  ["Flink","Stress-test staffing before changing the promise","twin","docs/twin.md","Compare peak demand, staffing and the risk of missing the delivery promise.","Replay both staffing plans with matched shocks and compare expected margin, downside and SLA.","Consider queue capacity, labour constraints and the difference between planning scenarios and causal estimates.","Product analytics","Which output informs a downside-sensitive staffing decision?",["Margin distribution and SLA across matched scenarios","Average order volume alone","Best-case margin only"],"Inspect the lower-tail margin and service outcomes alongside the mean. Pilot the revised shifts before extending the offer area."],
  ["DHL","Test a hub expansion under a road closure","hub","network/README.md","Calculate serviceable population using travel time on Berlin roads.","Sum resident weights reachable within the threshold over the study population.","A p-median objective minimizes weighted distance. A coverage objective maximizes reachable weight. Capacity and outer-district coverage may change the ranking.","Geospatial","Which population denominator applies to the central hub result?",["1,945,847 represented residents","3,896,900 citywide block residents","All five cities combined"],"Limit the denominator to the central study. A citywide accessibility claim requires citywide network and demand coverage."],
  ["Berlin analytics engineering","Diagnose a duplicated event","quality","docs/metrics.md","Trace retries and delayed receipts before reporting operational KPIs.","Deduplicate stable event IDs and keep event time separate from ingestion time.","A watermark trades faster reporting against more late corrections. Replays should be deterministic and quarantined records should remain inspectable.","Data engineering","Which key makes a retry idempotent?",["The stable upstream event ID","The ingestion timestamp","The delivery district"],"Keep one canonical event per stable key and reconcile quarantined and accepted records. Define a correction policy for events arriving after the watermark."]
];

const careerModes = ["Employer demos", "Learning centre", "Challenge lab"];

function careerView() {
  return `<section class="career"><p class="eyebrow">KNOTEN / INTERVIEW PRACTICE</p>
  <h1>Make the call. Explain the evidence.</h1>
  <p>Explore Berlin delivery decisions, then practise defending them. Employer names identify interview contexts for this independent project.</p>
  <div class="bar" aria-label="Career tools">${careerModes.map((mode, i) => `<button type="button" aria-pressed="${i === 0}" onclick="showCareerMode(${i})">${mode}</button>`).join("")}</div>
  <div id="career-content">${careerContent(0)}</div></section>`;
}

function careerContent(mode) {
  return careerCases.map((entry, i) => {
    const [employer, title, page, code, beginner, intermediate, advanced, topic, question, choices, answer] = entry;
    const link = `<a href="#${page}">Open workbench</a> · <a href="https://github.com/karanzaveri/knoten/blob/main/${code}">Implementation ↗</a>`;
    if (mode === 0) return `<article><p class="eyebrow">${employer}</p><h2>${title}</h2><p>${beginner}</p><p><strong>In the interview</strong> ${question}</p>${link}</article>`;
    if (mode === 1) return `<article><h2>${topic}</h2><p>${beginner}</p><details><summary>Intermediate · method</summary><p>${intermediate}</p></details><details><summary>Advanced · assumptions and trade-offs</summary><p>${advanced}</p></details><details><summary>Recall · ${question}</summary><p>${answer}</p></details>${link}</article>`;
    const ordered = choices.map((_, offset) => (offset + i) % choices.length);
    return `<article><h2>${topic}</h2><form onsubmit="scoreCareer(event,${i})"><fieldset><legend>${question}</legend>${ordered.map(index => `<label class="career-choice"><input type="radio" name="answer" value="${index}" required> ${choices[index]}</label>`).join("")}</fieldset><details><summary>Hint</summary><p>${intermediate}</p></details><button>Check answer</button><p role="status"></p><details><summary>Worked solution</summary><p>${answer}</p></details></form>${link}</article>`;
  }).join("");
}

function showCareerMode(mode) {
  document.querySelectorAll(".career .bar button").forEach((button, index) => {
    button.setAttribute("aria-pressed", index === mode);
  });
  $("career-content").innerHTML = careerContent(mode);
}

function scoreCareer(event, index) {
  event.preventDefault();
  const result = event.currentTarget.querySelector("[role=status]");
  const correct = new FormData(event.currentTarget).get("answer") === "0";
  result.textContent = correct ? `1 / 1. ${careerCases[index][10]}` : "0 / 1. Open the hint, then try again.";
}
