import { $ } from "../../shared/lib/dom.js";

export function createAssistantPanel() {
  const select = $("assistantSelect");
  const form = $("assistantForm");
  const documentForm = $("documentForm");
  const documentStatus = $("documentStatus");
  const documentList = $("documentList");
  const nameInput = $("assistantName");
  const systemPrompt = $("systemPrompt");
  const promptTemplate = $("promptTemplate");
  const documentInput = $("documentInput");

  /** @type {Record<string, any>} */
  let byId = {};

  function selectedId() {
    return select.value || "";
  }

  function renderDocumentList(assistant) {
    documentList.innerHTML = "";
    if (!assistant?.documents?.length) {
      documentStatus.textContent = "No documents uploaded yet.";
      documentStatus.classList.remove("ok");
      return;
    }
    const totalChunks = assistant.documents.reduce(
      (n, d) => n + (d.chunk_count || 0),
      0,
    );
    documentStatus.textContent = `${assistant.documents.length} document(s) · ${totalChunks} chunks in collection`;
    documentStatus.classList.add("ok");
    for (const doc of assistant.documents) {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = doc.doc_url;
      a.target = "_blank";
      a.rel = "noopener";
      a.textContent = doc.title || doc.filename;
      li.appendChild(a);
      const meta = document.createElement("span");
      meta.className = "doc-meta";
      meta.textContent = ` · ${doc.chunk_count} chunks · ${doc.chunking_strategy}`;
      li.appendChild(meta);
      documentList.appendChild(li);
    }
  }

  function updateDocumentStatus() {
    const id = selectedId();
    renderDocumentList(byId[id]);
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
      const n = a.document_count || 0;
      opt.textContent = `${a.name}${n ? ` (${n} docs)` : " (no docs)"}`;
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
    const files = documentInput.files;
    if (!files?.length) {
      alert("Choose one or more documents.");
      return;
    }
    const fd = new FormData();
    for (const file of files) {
      fd.append("files", file);
    }
    documentStatus.textContent = "Ingesting… (convert → chunk → embed)";
    const res = await fetch(`/api/assistants/${id}/documents`, {
      method: "POST",
      body: fd,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      alert(data.detail || "Upload failed");
      documentStatus.textContent = "Upload failed.";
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
