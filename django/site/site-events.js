(async () => {
  const list = document.querySelector("#news [data-track]");
  if (!list) return;
  try {
    const response = await fetch("/api/events/", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const { events } = await response.json();
    if (!events.length) {
      list.innerHTML = '<li class="card"><div class="card__body"><h3 class="card__title">События скоро появятся</h3><p class="card__text">Следите за обновлениями музея.</p></div></li>';
      return;
    }
    const escapeHtml = (value) => String(value || "").replace(/[&<>'"]/g, (char) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
    })[char]);
    list.innerHTML = events.map((event) => `
      <li class="card event-card" data-card>
        ${event.image ? `<a class="card__img" href="${escapeHtml(event.image)}" data-zoom data-caption="${escapeHtml(event.title)}"><img src="${escapeHtml(event.image)}" alt="${escapeHtml(event.title)}" loading="lazy"></a>` : ""}
        <div class="card__body">
          <div class="card__meta">${event.date ? `<time>${escapeHtml(event.date)}</time>` : ""}${event.category ? `<span class="card__tag">${escapeHtml(event.category)}</span>` : ""}</div>
          <h3 class="card__title">${escapeHtml(event.title)}</h3>
          <p class="card__text">${escapeHtml(event.summary)}</p>
          ${event.details ? `<details class="news__details"><summary>Подробнее</summary><p>${escapeHtml(event.details).replace(/\n/g, "<br>")}</p></details>` : ""}
          ${event.url ? `<a class="card__buy" href="${escapeHtml(event.url)}" target="_blank" rel="noopener">${escapeHtml(event.link_text || "Подробнее")} →</a>` : ""}
        </div>
      </li>`).join("");
    initEventsSlider(list);
  } catch (error) {
    console.error("Не удалось загрузить события", error);
  }

  function initEventsSlider(track) {
    const section = track.closest("#news");
    if (!section) return;
    const oldPrev = section.querySelector("[data-prev]");
    const oldNext = section.querySelector("[data-next]");
    if (!oldPrev || !oldNext) return;

    const prev = oldPrev.cloneNode(true);
    const next = oldNext.cloneNode(true);
    oldPrev.replaceWith(prev);
    oldNext.replaceWith(next);

    const step = () => {
      const card = track.querySelector(".card");
      if (!card) return track.clientWidth;
      const gap = parseFloat(getComputedStyle(track).columnGap || getComputedStyle(track).gap) || 0;
      return card.getBoundingClientRect().width + gap;
    };
    const update = () => {
      const max = Math.max(0, track.scrollWidth - track.clientWidth);
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft >= max - 2;
    };
    prev.addEventListener("click", () => track.scrollBy({ left: -step(), behavior: "smooth" }));
    next.addEventListener("click", () => track.scrollBy({ left: step(), behavior: "smooth" }));
    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update, { passive: true });
    requestAnimationFrame(update);
  }
})();
