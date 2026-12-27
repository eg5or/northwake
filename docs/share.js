// Never share the visitor's query parameters, fragment or referrer.
(() => {
  const button = document.getElementById("share");
  const label = button.querySelector("span");
  const status = document.getElementById("share-status");
  const manual = document.getElementById("share-url");
  const url = document.querySelector('link[rel="canonical"]').href;
  const ru = document.documentElement.lang === "ru";
  const payload = { url };

  function offerCopy() {
    label.textContent = ru ? "Скопировать ссылку" : "Copy site link";
    button.onclick = async () => {
      status.textContent = "";
      manual.hidden = true;
      try {
        await navigator.clipboard.writeText(url);
        status.textContent = ru ? "Ссылка на сайт скопирована." : "Site link copied.";
      } catch {
        status.textContent = ru ? "Скопируйте адрес вручную из поля ниже." : "Copy the address manually from the field below.";
        manual.value = url;
        manual.hidden = false;
        // A permission prompt can outlast the user's focus on this control.
        if (document.activeElement === button || document.activeElement === document.body) {
          manual.focus();
          manual.select();
        }
      }
    };
  }

  function canShare() {
    try {
      return typeof navigator.share === "function" && (!navigator.canShare || navigator.canShare(payload));
    } catch {
      return false;
    }
  }

  if (canShare()) {
    button.onclick = async () => {
      try {
        await navigator.share(payload);
      } catch (error) {
        if (error?.name === "AbortError") return;
        // A denied share never writes to the clipboard. Copying needs a separate click.
        offerCopy();
        status.textContent = ru ? "Меню недоступно. Можно скопировать ссылку." : "Sharing unavailable. You can copy the link instead.";
      }
    };
  } else {
    offerCopy();
  }
  button.hidden = false;
})();
