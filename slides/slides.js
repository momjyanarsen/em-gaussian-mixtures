/* Minimal deck: arrow keys, space, PageUp/PageDown, Home/End, F for fullscreen.
   The slide number is kept in the URL hash (#3), so a link opens that slide. */
(function () {
  "use strict";
  const stage = document.getElementById("stage");
  const slides = [...stage.querySelectorAll(".slide")];
  const count = document.getElementById("count");
  const bar = document.getElementById("bar");
  let i = 0, demoMounted = false;

  function fit() {
    const s = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    stage.style.transform = `translate(-50%, -50%) scale(${s})`;
  }

  function show(n) {
    i = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((el, j) => el.classList.toggle("on", j === i));
    count.textContent = `${i + 1} / ${slides.length}`;
    bar.style.width = `${((i + 1) / slides.length) * 100}%`;
    if (location.hash !== "#" + (i + 1)) history.replaceState(null, "", "#" + (i + 1));
    if (slides[i].hasAttribute("data-demo") && !demoMounted && window.EMDemo) {
      demoMounted = true;
      window.EMDemo.mount(document.getElementById("slide-demo"), { compact: true, n: 500, delta: 2.5 });
    }
  }

  document.addEventListener("keydown", (e) => {
    if (e.target.closest("input, button")) {
      if (e.key !== "PageDown" && e.key !== "PageUp") return;
    }
    if (["ArrowRight", "PageDown", " "].includes(e.key)) { show(i + 1); e.preventDefault(); }
    else if (["ArrowLeft", "PageUp"].includes(e.key)) { show(i - 1); e.preventDefault(); }
    else if (e.key === "Home") show(0);
    else if (e.key === "End") show(slides.length - 1);
    else if (e.key === "f" || e.key === "F") toggleFull();
  });
  document.getElementById("prev").addEventListener("click", () => show(i - 1));
  document.getElementById("next").addEventListener("click", () => show(i + 1));
  document.getElementById("full").addEventListener("click", toggleFull);

  function toggleFull() {
    if (document.fullscreenElement) document.exitFullscreen();
    else document.documentElement.requestFullscreen && document.documentElement.requestFullscreen();
  }

  window.addEventListener("resize", fit);
  window.addEventListener("hashchange", () => show(parseInt(location.hash.slice(1), 10) - 1 || 0));

  fit();
  show((parseInt(location.hash.slice(1), 10) || 1) - 1);
})();
