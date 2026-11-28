import { escapeHtml } from "../../shared/lib/dom.js";
import { renderMarkdown } from "../../shared/lib/markdown.js";

export function createMessageList(messagesEl) {
  const emptyState = document.getElementById("emptyState");

  function hideEmpty() {
    emptyState?.classList.add("hidden");
  }

  function showEmpty() {
    if (!emptyState) return;
    emptyState.classList.remove("hidden");
    if (!messagesEl.contains(emptyState)) {
      messagesEl.appendChild(emptyState);
    }
  }

  function appendBubble(role, content) {
    hideEmpty();
    const bubble = document.createElement("div");
    bubble.className = `bubble ${role}`;
    const roleEl = document.createElement("div");
    roleEl.className = "role";
    roleEl.textContent = role;
    const body = document.createElement("div");
    body.className = "md";

    if (typeof content === "string") {
      body.innerHTML =
        role === "assistant"
          ? renderMarkdown(content)
          : escapeHtml(content).replace(/\n/g, "<br>");
    } else if (Array.isArray(content)) {
      for (const part of content) {
        if (part.type === "text") {
          const p = document.createElement("div");
          p.textContent = part.text;
          body.appendChild(p);
        } else if (part.type === "image_url") {
          const img = document.createElement("img");
          img.className = "attached";
          img.src = part.image_url.url;
          img.alt = "attached";
          body.appendChild(img);
        }
      }
    }

    bubble.appendChild(roleEl);
    bubble.appendChild(body);
    messagesEl.appendChild(bubble);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return { bubble, body };
  }

  function setAssistantMarkdown(body, text) {
    body.innerHTML = renderMarkdown(text || "");
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function clear() {
    messagesEl.innerHTML = "";
    showEmpty();
  }

  return { appendBubble, setAssistantMarkdown, clear };
}
