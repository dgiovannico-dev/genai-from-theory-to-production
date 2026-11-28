import { $ } from "../../shared/lib/dom.js";
import { renderMarkdown } from "../../shared/lib/markdown.js";
import { sendBaseline, sendStream } from "./chatApi.js";
import { createMessageList } from "./messageList.js";

export function createChatController({ contextView, imageAttach }) {
  const messagesEl = $("messages");
  const composer = $("composer");
  const input = $("input");
  const sendBtn = $("sendBtn");
  const clearBtn = $("clearBtn");
  const streamToggle = $("streamToggle");
  const list = createMessageList(messagesEl);

  /** @type {{role: string, content: any}[]} */
  let history = [];

  clearBtn.addEventListener("click", () => {
    history = [];
    list.clear();
    contextView.reset();
    imageAttach.clear();
  });

  composer.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    const userContent = imageAttach.buildUserContent(text);
    history.push({ role: "user", content: userContent });
    list.appendBubble("user", userContent);
    input.value = "";
    imageAttach.clear();

    sendBtn.disabled = true;
    const assistantUi = list.appendBubble(
      "assistant",
      streamToggle.checked ? "" : "…",
    );

    try {
      if (streamToggle.checked) {
        const result = await sendStream(history, {
          onMeta: (echo) => contextView.updateContext(echo),
          onToken: (soFar) => list.setAssistantMarkdown(assistantUi.body, soFar),
        });
        history.push({ role: "assistant", content: result.content });
        contextView.updateUsage(result.usage);
        contextView.mergeIntoContext({
          usage: result.usage,
          finish_reason: result.finish_reason,
          model: result.model,
        });
      } else {
        const data = await sendBaseline(history);
        const content = data.message.content || "";
        assistantUi.body.innerHTML = renderMarkdown(content);
        history.push({ role: "assistant", content });
        contextView.updateUsage(data.usage);
        contextView.updateContext({
          ...data.request_echo,
          usage: data.usage,
          finish_reason: data.finish_reason,
          model: data.model,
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
