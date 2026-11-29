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
    };
    contextView.updateContext(view);
    contextView.updateUsage(usage);
  }

  clearBtn.addEventListener("click", () => {
    history = [];
    list.clear();
    contextView.reset();
  });

  composer.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    const assistantId = getAssistantId?.();
    if (!assistantId) {
      alert("Create and select an assistant, then upload a .txt document.");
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
            });
          },
          onToken: (soFar) => list.setAssistantMarkdown(assistantUi.body, soFar),
        });
        history.push({ role: "assistant", content: result.content });
        showContext({
          filled_prompt: result.filled_prompt,
          usage: result.usage,
          finish_reason: result.finish_reason,
          model: result.model,
          request_echo: result.request_echo,
        });
      } else {
        const data = await sendBaseline(history, assistantId);
        const content = data.message.content || "";
        assistantUi.body.innerHTML = renderMarkdown(content);
        history.push({ role: "assistant", content });
        showContext({
          filled_prompt: data.filled_prompt,
          usage: data.usage,
          finish_reason: data.finish_reason,
          model: data.model,
          request_echo: data.request_echo,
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
