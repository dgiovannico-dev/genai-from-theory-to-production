import { $ } from "../../shared/lib/dom.js";
import { renderMarkdown } from "../../shared/lib/markdown.js";
import { sendBaseline, sendStream } from "./chatApi.js";
import { createMessageList } from "./messageList.js";

export function createChatController({ contextView, getAssistantId }) {
  const messagesEl = $("messages");
  const composer = $("composer");
  const input = $("input");
  const sendBtn = $("sendBtn");
  const clearBtn = $("clearBtn");
  const streamToggle = $("streamToggle");
  const list = createMessageList(messagesEl);
  const provenancePanel = $("provenancePanel");

  /** @type {{role: string, content: any}[]} */
  let history = [];

  function showContext(payload) {
    const filled = payload.filled_prompt;
    const usage = payload.usage;
    const view = {
      filled_prompt: filled,
      usage,
      finish_reason: payload.finish_reason,
      model: payload.model,
      request_echo: payload.request_echo,
      provenance: payload.provenance,
      refused: payload.refused,
    };
    contextView.updateContext(view);
    contextView.updateUsage(usage);
    renderSideProvenance(payload.provenance, payload.refused);
  }

  function renderSideProvenance(chunks, refused) {
    if (!provenancePanel) return;
    if (refused || !chunks?.length) {
      provenancePanel.innerHTML = refused
        ? "<em>Refusal — nothing passed the similarity threshold.</em>"
        : "<em>No chunks retrieved.</em>";
      return;
    }
    provenancePanel.innerHTML =
      "<strong>Injected chunks</strong><ul>" +
      chunks
        .map((c) => {
          const sim = Number(c.similarity).toFixed(3);
          return `<li><a href="${c.doc_url}" target="_blank" rel="noopener">${c.title || c.source}</a> · #${c.chunk_number} · ${sim}</li>`;
        })
        .join("") +
      "</ul>";
  }

  clearBtn.addEventListener("click", () => {
    history = [];
    list.clear();
    contextView.reset();
    if (provenancePanel) provenancePanel.textContent = "No retrieval yet.";
  });

  composer.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    const assistantId = getAssistantId?.();
    if (!assistantId) {
      alert("Create and select an assistant, then upload documents.");
      return;
    }

    history.push({ role: "user", content: text });
    list.appendBubble("user", text);
    input.value = "";

    sendBtn.disabled = true;
    const assistantUi = list.appendBubble(
      "assistant",
      streamToggle.checked ? "" : "…",
    );

    try {
      if (streamToggle.checked) {
        const result = await sendStream(history, assistantId, {
          onMeta: (meta) => {
            showContext({
              filled_prompt: meta.filled_prompt,
              request_echo: meta.request_echo,
              provenance: meta.provenance,
              refused: meta.refused,
            });
          },
          onToken: (soFar) => list.setAssistantMarkdown(assistantUi.body, soFar),
        });
        history.push({ role: "assistant", content: result.content });
        list.setProvenance(
          assistantUi.provenanceEl,
          result.provenance,
          result.usage,
          result.refused,
        );
        showContext({
          filled_prompt: result.filled_prompt,
          usage: result.usage,
          finish_reason: result.finish_reason,
          model: result.model,
          request_echo: result.request_echo,
          provenance: result.provenance,
          refused: result.refused,
        });
      } else {
        const data = await sendBaseline(history, assistantId);
        const content = data.message.content || "";
        assistantUi.body.innerHTML = renderMarkdown(content);
        history.push({ role: "assistant", content });
        list.setProvenance(
          assistantUi.provenanceEl,
          data.provenance,
          data.usage,
          data.refused,
        );
        showContext({
          filled_prompt: data.filled_prompt,
          usage: data.usage,
          finish_reason: data.finish_reason,
          model: data.model,
          request_echo: data.request_echo,
          provenance: data.provenance,
          refused: data.refused,
        });
      }
    } catch (err) {
      assistantUi.body.textContent = `Error: ${err.message || err}`;
    } finally {
      sendBtn.disabled = false;
      input.focus();
    }
  });

  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      composer.requestSubmit();
    }
  });
}
