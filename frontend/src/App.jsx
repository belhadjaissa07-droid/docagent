import { useEffect, useState } from "react";
import { checkHealth, processDocument, uploadFile } from "./api.js";
import DiffPanel from "./components/DiffPanel.jsx";
import IssuesPanel from "./components/IssuesPanel.jsx";
import SourcesPanel from "./components/SourcesPanel.jsx";
import SynthesisPanel from "./components/SynthesisPanel.jsx";

const INTENTS = [
  { id: "full_pipeline", label: "Visite guidée", hint: "Archives → web → vérif → cartel" },
  { id: "verify", label: "Authentifier", hint: "Fake news / contradictions" },
  { id: "correct", label: "Restaurer le texte", hint: "Correcteur de rédaction" },
  { id: "reformulate", label: "Réécrire le cartel", hint: "Autre formulation" },
  { id: "simplify", label: "Cartel grand public", hint: "Mots simples" },
  { id: "summarize", label: "Parcours d’expo", hint: "Synthèse structurée" },
];

const TABS = [
  { id: "issues", label: "Authentification" },
  { id: "diff", label: "Restauration" },
  { id: "synth", label: "Salle d’expo" },
  { id: "sources", label: "Archives" },
];

const EXHIBITS = [
  { title: "Salle 2006–2012", text: "Crises, soulèvements, bascules européennes" },
  { title: "Salle 2013–2019", text: "Migrations, accords, tensions politiques" },
  { title: "Salle 2020–2026", text: "Pandémie, guerre, recompositions" },
];

export default function App() {
  const [query, setQuery] = useState(
    "Quels sont les événements clés en Europe entre 2006 et 2026 ?"
  );
  const [sourceText, setSourceText] = useState("");
  const [intent, setIntent] = useState("full_pipeline");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [job, setJob] = useState(null);
  const [accepted, setAccepted] = useState([]);
  const [uploadInfo, setUploadInfo] = useState("");
  const [apiOnline, setApiOnline] = useState(null);
  const [useMock, setUseMock] = useState(false);
  const [tab, setTab] = useState("issues");
  const [chatLog, setChatLog] = useState([]);

  useEffect(() => {
    let alive = true;
    async function poll() {
      const ok = await checkHealth();
      if (!alive) return;
      setApiOnline(ok);
      // Live API when online; mock only when offline
      setUseMock(!ok);
    }
    poll();
    const id = setInterval(poll, 5000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  async function onUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    try {
      const res = await uploadFile(file, { useMock });
      setUploadInfo(`${res.filename} — ${res.chunks ?? "?"} chunks`);
      if (res.preview) setSourceText((prev) => prev || res.preview);
      setChatLog((log) => [
        ...log,
        { role: "system", text: `Document importé : ${res.filename}` },
      ]);
    } catch (err) {
      setError(String(err.message || err));
    }
  }

  async function onRun() {
    if (!query.trim() && !sourceText.trim()) {
      setError("Ajoute une question et/ou un texte source.");
      return;
    }
    setLoading(true);
    setError("");
    setChatLog((log) => [
      ...log,
      { role: "user", text: query || "(correction sur le texte collé)" },
    ]);

    try {
      const res = await processDocument(
        {
          query,
          source_text: sourceText,
          user_intent: intent,
          accepted_edit_ids: accepted,
        },
        { useMock }
      );
      setJob(res.job);
      setAccepted([]);
      setTab(intent === "verify" ? "issues" : intent.startsWith("correct") || intent === "reformulate" || intent === "simplify" ? "diff" : "synth");
      setChatLog((log) => [
        ...log,
        {
          role: "assistant",
          text: res.job?.final?.summary || res.job?.draft?.summary || "Analyse terminée.",
        },
      ]);
    } catch (err) {
      setError(String(err.message || err));
      setChatLog((log) => [
        ...log,
        { role: "system", text: `Erreur : ${err.message}` },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function toggleEdit(id) {
    setAccepted((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  }

  function download(filename, content, type) {
    const blob = new Blob([content], { type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  function exportMarkdown() {
    download("docagent-export.md", job?.final?.markdown || "", "text/markdown");
  }

  function exportJson() {
    const payload = {
      ...job,
      final: job?.final
        ? { ...job.final, accepted_edit_ids: accepted }
        : null,
    };
    download("docagent-export.json", JSON.stringify(payload, null, 2), "application/json");
  }

  return (
    <div className="app-shell">
      <header className="museum-hero">
        <div className="hero-inner">
          <div className="plaque">
            <p className="plaque-room">Musée des archives vivantes · 2006–2026</p>
            <h1 className="brand">DocAgent</h1>
            <p className="plaque-text">
              Entre dans la galerie : dépose une archive, authentifie les faits,
              restaure le texte, puis accroche un cartel clair pour le public.
            </p>
          </div>
          <div className="status-row">
            <span className={`dot ${apiOnline ? "dot-on" : "dot-off"}`} />
            <span className="status-text">
              {apiOnline ? `Atelier connecté` : "Atelier hors ligne"}
            </span>
            <label className="mock-toggle">
              <input
                type="checkbox"
                checked={useMock}
                onChange={(e) => setUseMock(e.target.checked)}
              />
              Visite simulée
            </label>
          </div>
        </div>
      </header>

      <div className="exhibit-strip" aria-hidden={false}>
        {EXHIBITS.map((item) => (
          <article key={item.title} className="exhibit-card">
            <strong>{item.title}</strong>
            <span>{item.text}</span>
          </article>
        ))}
      </div>

      <main className="layout">
        <section className="workspace">
          <h2 className="section-label">Atelier</h2>

          <div className="widget">
            <p className="widget-title">1 · Archive</p>
            <label className="field-label">Fichier PDF / MD / TXT</label>
            <div className="upload-row">
              <input
                type="file"
                accept=".pdf,.md,.txt,application/pdf,text/plain,text/markdown"
                onChange={onUpload}
              />
              {uploadInfo && <span className="upload-ok">{uploadInfo}</span>}
            </div>
          </div>

          <div className="widget">
            <p className="widget-title">2 · Question</p>
            <input
              className="field"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ex. Événements clés en 2015"
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  onRun();
                }
              }}
            />
          </div>

          <div className="widget">
            <p className="widget-title">3 · Texte</p>
            <textarea
              className="field field-area"
              value={sourceText}
              onChange={(e) => setSourceText(e.target.value)}
              placeholder="Colle un paragraphe à vérifier ou corriger…"
            />
          </div>

          <div className="widget">
            <p className="widget-title">4 · Action</p>
            <div className="intent-row">
              {INTENTS.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className={`intent ${intent === item.id ? "intent-active" : ""}`}
                  onClick={() => setIntent(item.id)}
                  title={item.hint}
                >
                  {item.label}
                </button>
              ))}
            </div>
            <button
              type="button"
              className="btn btn-primary"
              style={{ marginTop: "0.75rem" }}
              disabled={loading}
              onClick={onRun}
            >
              {loading ? "Traitement…" : "Lancer"}
            </button>
            {error && <p className="error">{error}</p>}
          </div>

          {!!chatLog.length && (
            <div className="widget">
              <p className="widget-title">Carnet</p>
              <div className="chat">
                <ul>
                  {chatLog.map((m, i) => (
                    <li key={i} className={`bubble bubble-${m.role}`}>
                      {m.text}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </section>

        <section className="results">
          <div className="results-head">
            <h2 className="section-label">Résultats</h2>
            {job && (
              <div className="btn-row">
                <button type="button" className="btn btn-secondary" onClick={exportMarkdown}>
                  Catalogue MD
                </button>
                <button type="button" className="btn btn-secondary" onClick={exportJson}>
                  Fiche JSON
                </button>
              </div>
            )}
          </div>

          {!job && (
            <div className="placeholder">
              <p>
                1) Ajoute une archive · 2) Pose une question · 3) Choisis une action · 4) Lance.
                Les onglets <strong>Authentification</strong>, <strong>Restauration</strong>,
                <strong> Expo</strong> et <strong>Archives</strong> apparaîtront ici.
              </p>
            </div>
          )}

          {job && (
            <>
              <div className="tabs" role="tablist">
                {TABS.map((t) => (
                  <button
                    key={t.id}
                    type="button"
                    role="tab"
                    aria-selected={tab === t.id}
                    className={`tab ${tab === t.id ? "tab-active" : ""}`}
                    onClick={() => setTab(t.id)}
                  >
                    {t.label}
                  </button>
                ))}
              </div>

              <div className="tab-panel">
                {tab === "issues" && (
                  <IssuesPanel
                    conflicts={job.conflicts}
                    missing={job.missing}
                    claims={job.claims}
                  />
                )}
                {tab === "diff" && (
                  <DiffPanel
                    edits={job.edits}
                    accepted={accepted}
                    onToggle={toggleEdit}
                    onAcceptAll={() => setAccepted((job.edits || []).map((e) => e.id))}
                    onRejectAll={() => setAccepted([])}
                  />
                )}
                {tab === "synth" && <SynthesisPanel job={job} />}
                {tab === "sources" && (
                  <SourcesPanel ragHits={job.rag_hits} webHits={job.web_hits} />
                )}
              </div>

              {!!accepted.length && (
                <p className="accepted-note">
                  {accepted.length} modification(s) acceptée(s) — inclus dans l&apos;export JSON.
                </p>
              )}
            </>
          )}
        </section>
      </main>
    </div>
  );
}
