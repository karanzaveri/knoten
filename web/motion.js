gsap.registerPlugin(ScrollTrigger);
let story;
function disposeStory() {
  story?.revert();
  story = null;
}
function updateScores() {
  const policy = simulation.policies[selected];
  document.querySelector(".results").innerHTML =
    `<div><b>${policy.reliability}%</b>On time</div><div><b>−€${Math.abs(policy.margin).toFixed(0)}</b>Shift contribution</div>`;
}
function switchRule(index) {
  selected = index;
  cancelAnimationFrame(animation);
  runAnimation();
  updateScores();
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches)
    gsap.from(".results b", {y: 10, opacity: 0, duration: .32, stagger: .06});
}
function enterReplay() {
  const stage = document.querySelector(".street-scene");
  if (getComputedStyle(stage).position !== "absolute") {
    stage.scrollIntoView({block:"start"});
    return;
  }
  if (glide) return glide.scrollTo(document.querySelector(".journey").offsetHeight - document.querySelector(".stage").offsetHeight,{duration:1.15});
  window.scrollTo({top: document.querySelector(".journey").offsetHeight - document.querySelector(".stage").offsetHeight, behavior:"smooth"});
}
function mountStory() {
  updateScores();
  story = gsap.matchMedia();
  setupStudio(story);
  trackStops(story);
  story.add("(min-aspect-ratio: 3/2)", () => {
    const title = document.querySelector(".type");
    const pitch = document.querySelector(".pitch");
    const poster = title.parentElement;
    // Use layout offsets so the scroll animation never feeds back into the fit.
    function fitPoster() {
      const room = pitch.offsetTop - poster.offsetTop - title.offsetTop - 18;
      title.style.setProperty("--fit", Math.min(1, Math.max(0, room / title.offsetHeight)));
    }
    const observer = new ResizeObserver(fitPoster);
    for (const element of [pitch.parentElement, pitch, title]) observer.observe(element);
    fitPoster();
    return () => {
      observer.disconnect();
      title.style.removeProperty("--fit");
    };
  });
  story.add("(prefers-reduced-motion: no-preference) and (min-height: 641px)", () => {
    gsap.from(".type span", {yPercent:110, duration:.72, stagger:.04, ease:"power4.out"});
    gsap.from(".pitch > *", {opacity:0, y:14, duration:.5, delay:.36});
    const reveal = document.querySelector(".street-scene");
    const cover = document.querySelector(".photograph");
    const sequence = gsap.timeline({
      scrollTrigger: {
        trigger:".journey", start:"top 72px", end:"bottom bottom", scrub:.22,
        onUpdate: self => {
          reveal.inert = self.progress < .6;
          cover.inert = !reveal.inert;
        }
      }
    });
    reveal.inert = true;
    sequence.to(".type", {xPercent:-8, duration:1},0)
      .to(".pitch,.signature",{y:12,opacity:0,duration:.4},0)
      .fromTo(reveal,{clipPath:"inset(0 0 0 100%)"},{clipPath:"inset(0 0 0 0%)",duration:.85,ease:"power2.inOut"},.11)
      .from(".decision > *",{y:20,opacity:0,stagger:.04,duration:.35},.67);
    return () => { reveal.inert = cover.inert = false; };
  });
}

function probeChart(input) {
  const plot = input.parentElement;
  const values = JSON.parse(plot.dataset.values);
  const [label, estimate, actual, low, high] = values[input.valueAsNumber];
  const output = plot.querySelector("output");
  const parts = [label, (page === "forecast" ? "Forecast " : "Value ") + num(estimate)];
  if (actual != null) parts.push((page === "forecast" ? "Actual " : "Comparison ") + num(actual));
  if (low != null && high != null) parts.push("Range " + num(low) + "–" + num(high));
  output.textContent = parts.join("  ·  ");
  input.setAttribute("aria-valuetext", output.textContent);
  output.hidden = false;
  const line=plot.querySelector(".cross"), x=plot.querySelectorAll("circle")[input.valueAsNumber].getAttribute("cx");
  line.setAttribute("x1",x);line.setAttribute("x2",x);line.setAttribute("visibility","visible");
  plot.querySelectorAll("circle").forEach((point,index) => {
    point.classList.toggle("inspected", index === input.valueAsNumber);
  });
}
W.addEventListener("pointermove", e => {
  if (!e.target.matches(".probe")) return;
  const input = e.target;
  input.value = Math.round(input.max * e.offsetX / input.clientWidth);
  probeChart(input);
});
for (const type of ["input","focusin"]) W.addEventListener(type, e => {
  if (e.target.matches(".probe")) probeChart(e.target);
});
for (const type of ["pointerout","focusout"]) W.addEventListener(type, e => {
  if (!e.target.matches(".probe")) return;
  e.target.nextElementSibling.hidden = true;
  e.target.parentElement.querySelector(".cross").setAttribute("visibility","hidden");
  e.target.parentElement.querySelector(".inspected")?.classList.remove("inspected");
});
