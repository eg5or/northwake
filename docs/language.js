// The root uses the browser language. Explicit language links take priority.
(() => {
  const page = document.documentElement.lang;
  const preferred = navigator.language || "";
  const choice = new URLSearchParams(location.search).get("lang");
  const section = /^#(top|builds|performance|start|faq|privacy|recovery|redirects|startup|mac-switch|iphone|android)$/.test(location.hash)
    ? location.hash : "";

  if (page === "en" && choice !== "en" && /^ru(-|$)/i.test(preferred)) {
    location.replace((location.protocol === "file:" ? "ru/index.html" : "ru/") + section);
    return;
  }
  document.addEventListener("DOMContentLoaded", () => {
    const link = document.getElementById("language");
    const base = link.getAttribute("href");
    function keepSection() {
      const current = location.hash;
      const target = document.getElementById(current.slice(1));
      link.setAttribute("href", base + (target ? current : ""));
      if (target instanceof HTMLDetailsElement) target.open = true;
    }
    keepSection();
    window.addEventListener("hashchange", keepSection);
  });
})();
