/* MAER 1.0 mobile navigation */
(function () {
  function init() {
    const btn = document.getElementById("btnMenu");
    const drawer = document.getElementById("mobileNav");
    if (!btn || !drawer) return;
    const close = () => {
      drawer.classList.remove("open");
      btn.setAttribute("aria-expanded", "false");
    };
    const toggle = () => {
      const open = !drawer.classList.contains("open");
      drawer.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    };
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      toggle();
    });
    drawer.querySelectorAll("a").forEach((a) => a.addEventListener("click", close));
    window.addEventListener("resize", () => {
      if (window.innerWidth >= 901) close();
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
