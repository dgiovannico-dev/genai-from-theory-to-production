/**
 * Parse an SSE byte stream; call onEvent for each JSON `data:` payload.
 */
export async function readSseJson(response, onEvent) {
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  const dispatchPart = (part) => {
    const line = part.trim();
    if (!line.startsWith("data:")) return;
    onEvent(JSON.parse(line.slice(5).trim()));
  };

  while (true) {
    const { value, done } = await reader.read();
    if (done) {
      buffer += decoder.decode();
      break;
    }
    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";
    for (const part of parts) dispatchPart(part);
  }

  // Some servers close the stream without a trailing "\n\n".
  if (buffer.trim()) dispatchPart(buffer);
}
