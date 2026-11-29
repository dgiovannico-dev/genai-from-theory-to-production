import { readSseJson } from "../../shared/lib/sse.js";

async function raiseIfNotOk(res) {
  if (res.ok) return;
  const err = await res.json().catch(() => ({ detail: res.statusText }));
  throw new Error(err.detail || res.statusText);
}

export async function sendBaseline(messages) {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages, stream: false }),
  });
  await raiseIfNotOk(res);
  return res.json();
}

export async function sendStream(messages, { onMeta, onToken } = {}) {
  const res = await fetch("/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages, stream: true }),
  });
  await raiseIfNotOk(res);

  let full = "";
  let usage = null;
  let finishReason = null;
  let model = null;
  let gotDone = false;

  try {
    await readSseJson(res, (data) => {
      if (data.type === "meta") {
        onMeta?.(data.request_echo);
      } else if (data.type === "token") {
        full += data.content;
        onToken?.(full);
      } else if (data.type === "done") {
        gotDone = true;
        usage = data.usage;
        finishReason = data.finish_reason;
        model = data.model;
      } else if (data.type === "error") {
        throw new Error(data.detail || "stream error");
      }
    });
  } catch (_streamErr) {
    // If the stream breaks mid-flight, fall back to one-shot completion.
    const fallback = await sendBaseline(messages);
    const fallbackContent = fallback.message.content || "";
    onToken?.(fallbackContent);
    return {
      content: fallbackContent,
      usage: fallback.usage,
      finish_reason: fallback.finish_reason,
      model: fallback.model,
    };
  }

  if (!gotDone) {
    // Defensive fallback: stream ended unexpectedly without terminal event.
    const fallback = await sendBaseline(messages);
    const fallbackContent = fallback.message.content || "";
    onToken?.(fallbackContent);
    return {
      content: fallbackContent,
      usage: fallback.usage,
      finish_reason: fallback.finish_reason,
      model: fallback.model,
    };
  }

  return { content: full, usage, finish_reason: finishReason, model };
}
