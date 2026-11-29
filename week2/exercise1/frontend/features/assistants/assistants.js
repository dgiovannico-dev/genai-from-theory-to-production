import { $ } from "../../shared/lib/dom.js";

export function createAssistantPanel() {
  const select = $("assistantSelect");
  const form = $("assistantForm");
  const documentForm = $("documentForm");
  const documentStatus = $("documentStatus");
  const nameInput = $("assistantName");
  const systemPrompt = $("systemPrompt");
  const promptTemplate = $("promptTemplate");
  const documentInput = $("documentInput");

  /** @type {Record<string, any>} */
  let byId = {};

  function selectedId() {
    return select.value || "";
  }

  function updateDocumentStatus() {
    const id = selectedId();
    const assistant = byId[id];
    if (!assistant) {
      documentStatus.textContent = "Select an assistant first.";
      return;
    }
    if (assistant.has_document) {
      documentStatus.textContent = `Document ready: ${assistant.document_filename}`;
      documentStatus.classList.add("ok");
    } else {
      documentStatus.textContent = "No document uploaded yet.";
      documentStatus.classList.remove("ok");
    }
  }

  function renderOptions(assistants, preferredId) {
    byId = Object.fromEntries(assistants.map((a) => [a.id, a]));
    const current = preferredId || select.value;
    select.innerHTML = "";
    if (!assistants.length) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "— create one first —";
      select.appendChild(opt);
      updateDocumentStatus();
      return;
    }
    for (const a of assistants) {
      const opt = document.createElement("option");
      opt.value = a.id;
      opt.textContent = `${a.name}${a.has_document ? "" : " (no doc)"}`;
      select.appendChild(opt);
    }
    if (current && byId[current]) {
      select.value = current;
    }
    updateDocumentStatus();
  }

  async function refresh(preferredId) {
    const res = await fetch("/api/assistants");
    if (!res.ok) throw new Error("Failed to load assistants");
    const data = await res.json();
    renderOptions(data, preferredId);
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = {
      name: nameInput.value.trim(),
      system_prompt: systemPrompt.value.trim(),
      prompt_template: promptTemplate.value.trim(),
    };
    const res = await fetch("/api/assistants", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      alert(data.detail || "Could not create assistant");
      return;
    }
    nameInput.value = "";
    await refresh(data.id);
  });

  documentForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = selectedId();
    if (!id) {
      alert("Create or select an assistant first.");
      return;
    }
    const file = documentInput.files?.[0];
    if (!file) {
      alert("Choose a .txt file.");
      return;
    }
    const fd = new FormData();
    fd.append("file", file);
    const res = await fetch(`/api/assistants/${id}/document`, {
      method: "POST",
      body: fd,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      alert(data.detail || "Upload failed");
      return;
    }
    documentInput.value = "";
    await refresh(id);
  });

  select.addEventListener("change", updateDocumentStatus);

  return {
    refresh,
    getSelectedId: selectedId,
  };
}
