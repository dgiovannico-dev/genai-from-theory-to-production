import { readSseJson } from "../../shared/lib/sse.js";

async function raiseIfNotOk(res) {
  if (res.ok) return;
  const err = await res.json().catch(() => ({ detail: res.statusText }));
  throw new Error(err.detail || res.statusText);
}

export async function sendBaseline(messages, assistantId) {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      messages,
      stream: false,
      assistant_id: assistantId || null,
    }),
  });
  await raiseIfNotOk(res);
  return res.json();
}

export async function sendStream(messages, assistantId, { onMeta, onToken } = {}) {
  const res = await fetch("/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      messages,
      stream: true,
      assistant_id: assistantId || null,
    }),
  });
  await raiseIfNotOk(res);

  let full = "";
  let usage = null;
  let finishReason = null;
  let model = null;
  let filledPrompt = null;
  let provenance = [];
  let refused = false;
  let gotDone = false;

  try {
    await readSseJson(res, (data) => {
      if (data.type === "meta") {
        filledPrompt = data.filled_prompt || filledPrompt;
        provenance = data.provenance || provenance;
        refused = Boolean(data.refused);
        onMeta?.(data);
      } else if (data.type === "token") {
        full += data.content;
        onToken?.(full);
      } else if (data.type === "done") {
        gotDone = true;
        usage = data.usage;
        finishReason = data.finish_reason;
        model = data.model;
        filledPrompt = data.filled_prompt || filledPrompt;
        provenance = data.provenance || provenance;
        refused = Boolean(data.refused) || refused;
      } else if (data.type === "error") {
        throw new Error(data.detail || "stream error");
      }
    });
  } catch (_streamErr) {
    const fallback = await sendBaseline(messages, assistantId);
    const fallbackContent = fallback.message.content || "";
    onToken?.(fallbackContent);
    return {
      content: fallbackContent,
      usage: fallback.usage,
      finish_reason: fallback.finish_reason,
      model: fallback.model,
      filled_prompt: fallback.filled_prompt,
      request_echo: fallback.request_echo,
      provenance: fallback.provenance || [],
      refused: Boolean(fallback.refused),
    };
  }

  if (!gotDone) {
    const fallback = await sendBaseline(messages, assistantId);
    const fallbackContent = fallback.message.content || "";
    onToken?.(fallbackContent);
    return {
      content: fallbackContent,
      usage: fallback.usage,
      finish_reason: fallback.finish_reason,
      model: fallback.model,
      filled_prompt: fallback.filled_prompt,
      request_echo: fallback.request_echo,
      provenance: fallback.provenance || [],
      refused: Boolean(fallback.refused),
    };
  }

  return {
    content: full,
    usage,
    finish_reason: finishReason,
    model,
    filled_prompt: filledPrompt,
    provenance,
    refused,
  };
}
