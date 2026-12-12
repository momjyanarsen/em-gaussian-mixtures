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
    const d = items.filter((t) => t.status === "done").length;
    return `<div class="board"><h3>${title}<small>${d} / ${items.length} պատրաստ</small></h3><ul class="tasks">` +
      items.map((t) => `<li><span>${esc(t.title)}</span><span class="st st-${t.status}">${LABEL[t.status]}</span></li>`).join("") +
      `</ul></div>`;
  };
  $("#paper-status").innerHTML = statusList("Հոդվածի բաժինները", P.paper);
  $("#slides-status").innerHTML = statusList("Սլայդները", P.slides);

  // ---- tabs (WAI-ARIA tabs pattern) ----
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  function select(tab, focus) {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) tab.focus();
  }
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => select(t));
    t.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        const j = (i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length;
        select(tabs[j], true);
        e.preventDefault();
      }
    });
  });
  document.querySelectorAll("a[data-tab]").forEach((a) =>
    a.addEventListener("click", () => select(document.getElementById("tab-" + a.dataset.tab)))
  );

  // ---- current section in the top bar ----
  const links = [...document.querySelectorAll('.bar nav a[href^="#"]:not([data-tab="slides"])')];
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        links.forEach((a) => a.setAttribute("aria-current", a.getAttribute("href") === "#" + en.target.id));
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    ["plan", "progress", "preview"].forEach((id) => io.observe(document.getElementById(id)));
  }

  // ---- EM demo ----
  window.EMDemo.mount(document.getElementById("em-demo"), { n: 500, delta: 2.5 });
})();
