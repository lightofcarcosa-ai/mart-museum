document.addEventListener("DOMContentLoaded", () => {
  const upload = document.getElementById("id_image");
  if (!upload) return;
  const preview = document.createElement("section");
  preview.className = "event-preview";
  preview.innerHTML = `
    <h3>Предпросмотр карточки события</h3>
    <article class="event-preview__card">
      <div class="event-preview__frame" hidden><img alt="Фото события"></div>
      <div class="event-preview__body">
        <div class="event-preview__meta"><span data-value="event_date_text"></span><span data-value="category"></span></div>
        <h3 data-value="title"></h3>
        <p data-value="summary"></p>
        <details><summary>Подробнее</summary><p data-value="details"></p></details>
        <span class="event-preview__link"></span>
      </div>
    </article>`;
  upload.closest(".form-row").after(preview);
  const image = preview.querySelector("img");
  const frame = image.parentElement;
  const current = upload.closest(".form-row").querySelector("a[href]");
  const ticketUrl = document.getElementById("id_ticket_url");
  const linkText = document.getElementById("id_link_text");
  const ticket = preview.querySelector(".event-preview__link");
  const cropControls = ["crop_x", "crop_y", "crop_zoom"].map(name => document.getElementById("id_" + name));
  const cropOutputs = cropControls.map((input, index) => {
    input.type = "range";
    input.min = index === 2 ? "100" : "0";
    input.max = index === 2 ? "250" : "100";
    const output = document.createElement("output");
    output.htmlFor.add(input.id);
    input.after(output);
    input.addEventListener("input", updateCrop);
    return output;
  });
  const bindings = [...preview.querySelectorAll("[data-value]")].map(element => [
    document.getElementById("id_" + element.dataset.value), element,
  ]);
  let objectUrl;

  function updateCrop() {
    const positions = cropControls.map(input => input.value + "%");
    image.style.objectPosition = image.style.transformOrigin = positions.slice(0, 2).join(" ");
    image.style.scale = positions[2];
    cropOutputs.forEach((output, index) => { output.value = positions[index]; });
  }

  function updateText() {
    for (const [field, element] of bindings) {
      const value = field.value.trim();
      element.textContent = value || (field.id === "id_title" ? "Заголовок события" : "");
      element.hidden = !element.textContent;
    }
    preview.querySelector("details").hidden = !document.getElementById("id_details").value.trim();
    ticket.hidden = !ticketUrl.value.trim();
    ticket.textContent = (linkText.value.trim() || "Подробнее") + " →";
  }

  function updateImage() {
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = upload.files[0] ? URL.createObjectURL(upload.files[0]) : undefined;
    const source = objectUrl || current?.href;
    frame.hidden = true;
    if (source) image.src = source;
  }

  image.addEventListener("load", () => { frame.hidden = false; });
  image.addEventListener("error", () => { frame.hidden = true; });
  upload.addEventListener("change", updateImage);
  for (const field of [...bindings.map(([field]) => field), ticketUrl, linkText]) {
    field.addEventListener("input", updateText);
  }
  updateText();
  updateCrop();
  updateImage();
});
