/** API client — Lead (frontend) + Wejden (backend paths). */

import { MOCK_JOB } from "./mock.js";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function detailMessage(err, fallback) {
  if (typeof err?.detail === "string") return err.detail;
  if (Array.isArray(err?.detail)) return err.detail.map((d) => d.msg || d).join(", ");
  return fallback;
}

export async function checkHealth() {
  try {
    const res = await fetch(`${API_URL}/api/health`, { signal: AbortSignal.timeout(2500) });
    return res.ok;
  } catch {
    return false;
  }
}

export async function processDocument(payload, { useMock = false } = {}) {
  if (useMock) {
    await delay(600);
    return {
      job: {
        ...MOCK_JOB,
        query: payload.query || MOCK_JOB.query,
        source_text: payload.source_text || "",
        user_intent: payload.user_intent,
        final: {
          ...MOCK_JOB.final,
          accepted_edit_ids: payload.accepted_edit_ids || [],
        },
      },
    };
  }

  const res = await fetch(`${API_URL}/api/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(detailMessage(err, res.statusText));
  }
  return res.json();
}

export async function uploadFile(file, { useMock = false } = {}) {
  if (useMock) {
    await delay(400);
    const text = await file.text().catch(() => "");
    return {
      filename: file.name,
      chars: text.length || file.size,
      chunks: Math.max(1, Math.ceil((text.length || file.size) / 800)),
      preview: text.slice(0, 500) || `(mock) Fichier ${file.name} prêt pour indexation.`,
    };
  }

  const body = new FormData();
  body.append("file", file);
  const res = await fetch(`${API_URL}/api/upload`, { method: "POST", body });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(detailMessage(err, res.statusText));
  }
  return res.json();
}

function delay(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

export { API_URL };
