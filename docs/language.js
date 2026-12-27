// The root uses the browser language. Explicit language links take priority.
(() => {
  const page = document.documentElement.lang;
  const preferred = navigator.language || "";
  const choice = new URLSearchParams(location.search).get("lang");
  const known = /^#(top|main|builds|performance|start|faq|subscription|protocols|iphone|android|redirects|mac-switch|startup|recovery|tv-transfer|limitations|privacy)$/;

  if (page === "en" && choice !== "en" && /^ru(-|$)/i.test(preferred)) {
    const section = known.test(location.hash) ? location.hash : "";
    location.replace((location.protocol === "file:" ? "ru/index.html" : "ru/") + section);
    return;
  }
  document.addEventListener("DOMContentLoaded", () => {
    const link = document.getElementById("language");
    const base = link.getAttribute("href");
    let active = "";
    function pointTo(section) {
      active = section;
      link.setAttribute("href", base + section);
    }

    // Keep the last question the reader opened without changing browser history.
    for (const question of document.querySelectorAll("#faq details[id]")) {
      const section = "#" + question.id;
      question.addEventListener("toggle", () => {
        if (question.open) pointTo(section);
        else if (active === section) pointTo("#faq");
      });
    }

    function keepSection() {
      const current = location.hash;
      const target = document.getElementById(current.slice(1));
      pointTo(target ? current : "");
      if (target instanceof HTMLDetailsElement) {
        target.open = true;
        const summary = target.querySelector("summary");
        if (document.readyState === "complete") {
          summary.focus({ preventScroll: true });
        } else {
          // A browser can reset focus when it scrolls to the initial fragment.
          // Wait for that scroll and leave any subsequent user focus alone.
          window.addEventListener("load", () => requestAnimationFrame(() => {
            if (active === current && target.open && document.activeElement === document.body) {
              summary.focus({ preventScroll: true });
            }
          }), { once: true });
        }
      }
    }
    keepSection();
    window.addEventListener("hashchange", keepSection);
  });
})();
