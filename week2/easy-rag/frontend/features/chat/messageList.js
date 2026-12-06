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
    }

    bubble.appendChild(roleEl);
    bubble.appendChild(body);

    let provenanceEl = null;
    if (role === "assistant") {
      provenanceEl = document.createElement("div");
      provenanceEl.className = "provenance";
      provenanceEl.hidden = true;
      bubble.appendChild(provenanceEl);
    }

    messagesEl.appendChild(bubble);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return { bubble, body, provenanceEl };
  }

  function setAssistantMarkdown(body, text) {
    body.innerHTML = renderMarkdown(text || "");
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function setProvenance(provenanceEl, chunks, usage, refused) {
    if (!provenanceEl) return;
    provenanceEl.hidden = false;
    if (refused || !chunks?.length) {
      provenanceEl.innerHTML =
        `<div class="prov-head">Provenance</div>` +
        `<p class="prov-empty">No chunks injected` +
        (refused ? " — honest refusal (threshold gate)." : ".") +
        `</p>` +
        (usage
          ? `<p class="prov-usage">prompt_tokens=${usage.prompt_tokens} · completion_tokens=${usage.completion_tokens}</p>`
          : "");
      return;
    }
    const rows = chunks
      .map((c) => {
        const label = escapeHtml(c.title || c.source || "document");
        const href = escapeHtml(c.doc_url || "#");
        const sim = Number(c.similarity).toFixed(3);
        const n = c.chunk_number;
        return (
          `<li><a href="${href}" target="_blank" rel="noopener">${label}</a>` +
          ` · chunk ${n} · similarity ${sim}</li>`
        );
      })
      .join("");
    provenanceEl.innerHTML =
      `<div class="prov-head">Provenance</div><ul class="prov-list">${rows}</ul>` +
      (usage
        ? `<p class="prov-usage">prompt_tokens=${usage.prompt_tokens} · completion_tokens=${usage.completion_tokens}</p>`
        : "");
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function clear() {
    messagesEl.innerHTML = "";
    showEmpty();
  }

  return { appendBubble, setAssistantMarkdown, setProvenance, clear };
}
