export function configureMarkdown() {
  if (typeof marked !== "undefined") {
    marked.setOptions({ breaks: true, gfm: true });
  }
}

export function renderMarkdown(text) {
  if (typeof marked === "undefined") {
    return escapeFallback(text);
  }
  return marked.parse(text || "");
}

function escapeFallback(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll("\n", "<br>");
}
