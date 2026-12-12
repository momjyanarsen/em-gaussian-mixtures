/* Renders plan and progress from window.PROJECT, starts the EM demo,
   and runs the preview tabs. */
(function () {
  "use strict";
  const P = window.PROJECT;
  const $ = (s) => document.querySelector(s);
  const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const LABEL = { done: "Արված", doing: "Ընթացքում", todo: "Սպասում է" };
  const ownerName = (id) => {
    const m = P.team.find((x) => x.id === id);
    return m ? m.name : "Պատասխանատու չկա";
  };

  // ---- meta ----
  $("#updated").textContent = P.updated;
  $("#team-list").textContent = P.team.map((m) => m.name).join(", ");

  // ---- plan: phases ----
  $("#phases").innerHTML = P.phases.map((ph) =>
    `<li class="phase"><div><h3>${esc(ph.title)}</h3><p>${esc(ph.text)}</p></div>` +
    `<ul>${ph.tasks.map((t) => `<li>${esc(t.t)}</li>`).join("")}</ul></li>`
  ).join("");

  // ---- progress: overall ----
  const all = P.phases.flatMap((p) => p.tasks);
  const count = (s) => all.filter((t) => t.status === s).length;
  const nDone = count("done"), nDoing = count("doing"), nAll = all.length;
  const pct = Math.round((100 * (nDone + 0.5 * nDoing)) / nAll);
  $("#overall-num").innerHTML = `${pct}<small>%</small>`;
  $("#overall-text").textContent =
    `${nAll} առաջադրանքից ${nDone}-ը արված է, ${nDoing}-ը ընթացքում է։ Ընթացքում եղածը հաշվում ենք կեսով։`;
  const track = $("#track");
  track.setAttribute("aria-label", `Առաջընթաց ${pct} տոկոս`);
  track.innerHTML = all
    .slice()
    .sort((a, b) => ["done", "doing", "todo"].indexOf(a.status) - ["done", "doing", "todo"].indexOf(b.status))
    .map((t) => `<span class="${t.status}" style="flex:1"></span>`)
    .join("");

  // ---- milestones ----
  $("#milestones").innerHTML = P.milestones.map((m) =>
    `<li class="${m.done ? "done" : ""}"><b>${esc(m.title)}</b>` +
    `<span>${m.done ? "Արված" + (m.date ? ", " + esc(m.date) : "") : m.date ? esc(m.date) : "Ամսաթիվը կհայտարարվի"}</span></li>`
  ).join("");

  // ---- boards per phase ----
  $("#boards").innerHTML = P.phases.map((ph) => {
    const d = ph.tasks.filter((t) => t.status === "done").length;
    return `<div class="board"><h3>${esc(ph.title)}<small>${d} / ${ph.tasks.length}</small></h3><ul class="tasks">` +
      ph.tasks.map((t) =>
        `<li><span>${esc(t.t)}</span><span class="st st-${t.status}">${LABEL[t.status]}</span>` +
        `<span class="who">${esc(ownerName(t.owner))}</span></li>`
      ).join("") + `</ul></div>`;
  }).join("");

  // ---- deliverable status under previews ----
  const statusList = (title, items) => {
    // status of the paper sections / slides, shown next to the preview
    const d = items.filter((t) => t.status === "done").length;
    return `<div class="board"><h3>${title}<small>${d} / ${items.length} պատրաստ</small></h3><ul class="tasks">` +
      items.map((t) => `<li><span>${esc(t.title)}</span><span class="st st-${t.status}">${LABEL[t.status]}</span></li>`).join("") +
      `</ul></div>`;
  };
  $("#paper-status").innerHTML = statusList("Հոդվածի բաժինները", P.paper);
  $("#slides-status").innerHTML = statusList("Սլայդները", P.slides);

  // ---- shortcuts on the overview ----
  $("#sc-progress").textContent = `${pct}% արված, ${nAll - nDone - nDoing} առաջադրանք սպասում է`;
  const ready = (items) => items.filter((t) => t.status === "done").length;
  $("#sc-paper").textContent = `${P.paper.length} բաժնից ${ready(P.paper)}-ը պատրաստ է, ${P.paper.filter((t) => t.status === "doing").length}-ը ընթացքում`;
  $("#sc-slides").textContent = `${P.slides.length} սլայդից ${ready(P.slides)}-ը պատրաստ է`;

  // ---- views: one section visible at a time, chosen by the URL hash ----
  const views = [...document.querySelectorAll("main > .view")];
  const navLinks = [...document.querySelectorAll(".bar nav a")];
  function route() {
    const id = location.hash.slice(1);
    const view = views.find((v) => v.id === id) || views[0];
    views.forEach((v) => (v.hidden = v !== view));
    navLinks.forEach((a) => {
      if (a.getAttribute("href") === "#" + view.id) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    // load a preview only when its view is opened for the first time
    view.querySelectorAll("iframe[data-src]").forEach((f) => { f.src = f.dataset.src; f.removeAttribute("data-src"); });
    document.title = (view.id === "overview" ? "" : view.querySelector("h2").textContent + ". ") + "Ե՞րբ է EM ալգորիթմը աշխատում";
    window.scrollTo(0, 0);
  }
  window.addEventListener("hashchange", () => {
    route();
    document.getElementById("main").focus({ preventScroll: true });
  });
  route();

  // ---- EM demo ----
  window.EMDemo.mount(document.getElementById("em-demo"), { n: 500, delta: 2.5 });
})();
