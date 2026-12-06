import { $ } from "../../shared/lib/dom.js";

export function createContextView() {
  const dump = $("contextDump");
  const promptTokens = $("promptTokens");
  const completionTokens = $("completionTokens");
  const totalTokens = $("totalTokens");

  function updateUsage(usage) {
    if (!usage) {
      promptTokens.textContent = "—";
      completionTokens.textContent = "—";
      totalTokens.textContent = "—";
      return;
    }
    promptTokens.textContent = String(usage.prompt_tokens ?? "—");
    completionTokens.textContent = String(usage.completion_tokens ?? "—");
    totalTokens.textContent = String(usage.total_tokens ?? "—");
  }

  function updateContext(payload) {
    dump.textContent = JSON.stringify(payload, null, 2);
  }

  function reset() {
    updateUsage(null);
    dump.textContent = "No request yet.";
  }

  function mergeIntoContext(extra) {
    try {
      const current = JSON.parse(dump.textContent);
      updateContext({ ...current, ...extra });
    } catch {
      updateContext(extra);
    }
  }

  return { updateUsage, updateContext, mergeIntoContext, reset };
}
