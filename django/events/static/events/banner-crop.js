document.addEventListener("DOMContentLoaded", () => {
  const desktop = document.querySelector("#id_desktop_image");
  const mobile = document.querySelector("#id_mobile_image");
  const x = document.querySelector("#id_crop_x");
  const y = document.querySelector("#id_crop_y");
  const zoom = document.querySelector("#id_crop_zoom");
  if (!desktop || !mobile || !x || !y || !zoom) return;

  const panel = document.createElement("div");
  panel.className = "banner-crop-panel";
  const label = document.createElement("label");
  const mobileMode = document.createElement("input");
  mobileMode.type = "checkbox";
  label.append(mobileMode, " Мобильный предпросмотр");
  const preview = document.createElement("article");
  preview.className = "banner-story banner-crop-preview";
  preview.innerHTML = `
    <div class="banner-story__text">
      <img class="banner-story__logo" src="/brand-logo-white.YAgI7JCG.svg" alt="М’АРТ" width="100" height="33">
      <div>
        <p class="banner-story__eyebrow"></p>
        <h2></h2>
        <p class="banner-story__subtitle"></p>
      </div>
      <div class="banner-story__footer">
        <p class="banner-story__date"></p>
        <span class="banner-story__ticket"></span>
      </div>
    </div>
    <div class="banner-story__art"><picture><img></picture></div>`;
  const photo = preview.querySelector(".banner-story__art img");
  photo.alt = "Предпросмотр кадра";
  photo.hidden = true;
  const status = document.createElement("p");
  status.setAttribute("role", "status");
  panel.append(label, preview, status);
  desktop.closest(".form-row").before(panel);

  let objectUrl;
  function showImage() {
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = undefined;
    const candidates = mobileMode.checked ? [mobile, desktop] : [desktop];
    let source;
    for (const input of candidates) {
      const file = input.files[0];
      if (file) {
        objectUrl = URL.createObjectURL(file);
        source = objectUrl;
        break;
      }
      const clear = document.getElementById(input.name + "-clear_id");
      const current = input.closest(".form-row").querySelector("a[href]");
      if (current && !clear?.checked) {
        source = current.href.replace("/media/banners/", "/photos/uploads/")
          .replace("/media/bundled/", "/photos/bundled/");
        break;
      }
    }
    preview.classList.toggle("banner-crop-preview--mobile", mobileMode.checked);
    photo.hidden = true;
    status.textContent = source ? "Загрузка предпросмотра…" : "Выберите изображение для кадрирования.";
    if (source) photo.src = source;
    else photo.removeAttribute("src");
  }
  photo.addEventListener("load", () => {
    photo.hidden = false;
    status.textContent = "Настройте положение и масштаб, затем сохраните баннер.";
  });
  photo.addEventListener("error", () => {
    photo.hidden = true;
    status.textContent = "Не удалось открыть изображение.";
  });

  const fields = {
    title: preview.querySelector("h2"),
    eyebrow: preview.querySelector(".banner-story__eyebrow"),
    subtitle: preview.querySelector(".banner-story__subtitle"),
    date_text: preview.querySelector(".banner-story__date"),
    ticket_label: preview.querySelector(".banner-story__ticket"),
  };
  const textLayout = document.getElementById("id_text_layout");
  const ticketUrl = document.getElementById("id_link_url");
  const textPanel = preview.querySelector(".banner-story__text");

  function updateText() {
    preview.classList.toggle("banner-crop-preview--image-only", !textLayout.checked);
    textPanel.hidden = !textLayout.checked;
    for (const [name, element] of Object.entries(fields)) {
      const value = document.getElementById("id_" + name).value.trim();
      element.textContent = name === "ticket_label" ? (value || "Купить билет") + " ↗" : value;
      element.hidden = name === "ticket_label" ? !ticketUrl.value.trim() : !value;
    }
  }
  for (const name of Object.keys(fields)) {
    document.getElementById("id_" + name).addEventListener("input", updateText);
  }
  textLayout.addEventListener("change", updateText);
  ticketUrl.addEventListener("input", updateText);

  function updateCrop() {
    photo.style.objectPosition = photo.style.transformOrigin = x.value + "% " + y.value + "%";
    photo.style.transform = "scale(" + Number(zoom.value) / 100 + ")";
    for (const input of [x, y, zoom]) {
      input.nextElementSibling.value = input.value + "%";
    }
  }
  for (const [input, min, max] of [[x, 0, 100], [y, 0, 100], [zoom, 100, 250]]) {
    input.type = "range";
    input.min = min;
    input.max = max;
    input.classList.add("banner-crop-range");
    input.after(document.createElement("output"));
    input.addEventListener("input", updateCrop);
  }
  for (const control of [desktop, mobile, mobileMode, document.getElementById("mobile_image-clear_id")]) {
    control?.addEventListener("change", showImage);
  }
  updateCrop();
  updateText();
  showImage();
});
