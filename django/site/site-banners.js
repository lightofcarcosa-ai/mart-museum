(async () => {
  const slider = document.querySelector("[data-banners]");
  const track = slider?.querySelector("[data-bn-track]");
  if (!slider || !track) return;
  try {
    const response = await fetch("/api/banners/", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const { banners } = await response.json();
    if (!banners.length) return;
    const escapeHtml = (value) => String(value || "").replace(/[&<>'"]/g, (char) => ({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"})[char]);
    track.innerHTML = banners.map((banner, index) => `
      <li class="bn__slide" aria-roledescription="слайд" aria-label="${index + 1} из ${banners.length}">
        ${banner.url ? `<a class="bn__link" href="${escapeHtml(banner.url)}" target="_blank" rel="noopener">` : '<div class="bn__link">'}
          <picture><source media="(max-width: 767px)" srcset="${escapeHtml(banner.mobile_image)}"><img src="${escapeHtml(banner.desktop_image)}" alt="${escapeHtml(banner.alt)}" loading="${index ? "lazy" : "eager"}"></picture>
        ${banner.url ? "</a>" : "</div>"}
      </li>`).join("");
    const dots = slider.querySelector(".bn__dots");
    if (dots) dots.innerHTML = banners.map((_, index) => `<button class="bn__dot" type="button" data-dynamic-dot="${index}" aria-label="Баннер ${index + 1}"><i></i></button>`).join("");
    const replaceButton = (selector) => {
      const oldButton = slider.querySelector(selector);
      if (!oldButton) return null;
      const button = oldButton.cloneNode(true);
      oldButton.replaceWith(button);
      return button;
    };
    const prev = replaceButton("[data-bn-prev]");
    const next = replaceButton("[data-bn-next]");
    const dynamicDots = [...slider.querySelectorAll("[data-dynamic-dot]")];
    const active = () => Math.round(track.scrollLeft / Math.max(1, track.clientWidth));
    const go = (index) => track.scrollTo({left:((index % banners.length) + banners.length) % banners.length * track.clientWidth, behavior:"smooth"});
    const update = () => dynamicDots.forEach((dot, index) => dot.setAttribute("aria-current", String(index === active())));
    prev?.addEventListener("click", () => go(active() - 1));
    next?.addEventListener("click", () => go(active() + 1));
    dynamicDots.forEach((dot, index) => dot.addEventListener("click", () => go(index)));
    track.addEventListener("scroll", update, {passive:true});
    update();
  } catch (error) {
    console.error("Не удалось загрузить верхний слайдер", error);
  }
})();
