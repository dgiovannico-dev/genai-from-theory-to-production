import { $ } from "../../shared/lib/dom.js";

export function createImageAttach() {
  const imageInput = $("imageInput");
  const imagePreview = $("imagePreview");
  let pendingImageDataUrl = null;

  function clear() {
    pendingImageDataUrl = null;
    imagePreview.classList.add("hidden");
    imagePreview.innerHTML = "";
    imageInput.value = "";
  }

  function buildUserContent(text) {
    if (!pendingImageDataUrl) return text;
    return [
      { type: "text", text },
      { type: "image_url", image_url: { url: pendingImageDataUrl } },
    ];
  }

  imageInput.addEventListener("change", () => {
    const file = imageInput.files && imageInput.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      pendingImageDataUrl = String(reader.result);
      imagePreview.classList.remove("hidden");
      imagePreview.innerHTML = "";
      const img = document.createElement("img");
      img.src = pendingImageDataUrl;
      img.alt = file.name;
      const label = document.createElement("span");
      label.textContent = file.name;
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "ghost";
      remove.textContent = "Remove";
      remove.addEventListener("click", clear);
      imagePreview.append(img, label, remove);
    };
    reader.readAsDataURL(file);
  });

  return { buildUserContent, clear };
}
