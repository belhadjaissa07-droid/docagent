import { useEffect, useState } from "react";
import { checkHealth, processDocument, uploadFile } from "./api.js";
import DiffPanel from "./components/DiffPanel.jsx";
import IssuesPanel from "./components/IssuesPanel.jsx";
import SourcesPanel from "./components/SourcesPanel.jsx";
import SynthesisPanel from "./components/SynthesisPanel.jsx";

const INTENTS = [
  { id: "full_pipeline", label: "Visite guidée", hint: "Archives → web → vérif → cartel" },
  { id: "verify", label: "Authentifier", hint: "Fake news / contradictions" },
  { id: "correct", label: "Restaurer", hint: "Correcteur de rédaction" },
  { id: "reformulate", label: "Réécrire", hint: "Autre formulation" },
  { id: "simplify", label: "Simplifier", hint: "Mots simples" },
  { id: "summarize", label: "Synthèse", hint: "Parcours structuré" },
];

const TABS = [
  { id: "issues", label: "Authentification" },
  { id: "diff", label: "Restauration" },
  { id: "synth", label: "Exposition" },
  { id: "sources", label: "Archives" },
];

const PERIODS = [
  { title: "2006–2012", text: "Crises et bascules" },
  { title: "2013–2019", text: "Migrations et accords" },
  { title: "2020–2026", text: "Pandémie et conflits" },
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
      setChatLog((log) => [...log, { role: "system", text: `Importé : ${res.filename}` }]);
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
      setTab(
        intent === "verify"
          ? "issues"
          : intent === "correct" || intent === "reformulate" || intent === "simplify"
            ? "diff"
            : "synth"
      );
      setChatLog((log) => [
        ...log,
        {
          role: "assistant",
          text: res.job?.final?.summary || res.job?.draft?.summary || "Analyse terminée.",
        },
      ]);
    } catch (err) {
      setError(String(err.message || err));
      setChatLog((log) => [...log, { role: "system", text: `Erreur : ${err.message}` }]);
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

  return (
    <div className="app-shell">
      <header className="topnav">
        <div className="brand-wrap">
          <h1 className="brand">DocAgent</h1>
          <p className="brand-sub">Archives 2006–2026</p>
        </div>
        <div className="status-pill">
          <span className={`dot ${apiOnline ? "dot-on" : "dot-off"}`} />
          <span>{apiOnline ? "Connecté" : "Hors ligne"}</span>
          <label className="mock-toggle">
            <input
              type="checkbox"
              checked={useMock}
              onChange={(e) => setUseMock(e.target.checked)}
            />
            Simulé
          </label>
        </div>
      </header>

      <div className="page">
        <section className="hero">
          <h2>Musée des archives vivantes</h2>
          <p>
            Dépose une archive, authentifie les faits, restaure le texte,
            puis exporte un cartel clair.
          </p>
        </section>

        <div className="period-row">
          {PERIODS.map((item) => (
            <article key={item.title} className="period-card">
              <strong>{item.title}</strong>
              <span>{item.text}</span>
            </article>
          ))}
        </div>

        <main className="layout">
          <section className="panel">
            <h2 className="panel-title">Atelier</h2>

            <div className="widget">
              <p className="widget-title">1 · Archive</p>
              <label className="field-label">PDF, Markdown ou texte</label>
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
              <div className="segmented">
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
                disabled={loading}
                onClick={onRun}
              >
                {loading ? "Traitement…" : "Continuer"}
              </button>
              {error && <p className="error">{error}</p>}
            </div>

            {!!chatLog.length && (
              <div className="widget">
                <p className="widget-title">Activité</p>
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

          <section className="panel">
            <div className="results-head">
              <h2 className="panel-title">Résultats</h2>
              {job && (
                <div className="btn-row">
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() =>
                      download("docagent-export.md", job?.final?.markdown || "", "text/markdown")
                    }
                  >
                    Exporter MD
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() =>
                      download(
                        "docagent-export.json",
                        JSON.stringify(
                          {
                            ...job,
                            final: job?.final
                              ? { ...job.final, accepted_edit_ids: accepted }
                              : null,
                          },
                          null,
                          2
                        ),
                        "application/json"
                      )
                    }
                  >
                    Exporter JSON
                  </button>
                </div>
              )}
            </div>

            {!job && (
              <div className="placeholder">
                <p>
                  Ajoute une archive, choisis une action, puis appuie sur Continuer.
                  Les onglets <strong>Authentification</strong>, <strong>Restauration</strong>,
                  <strong> Exposition</strong> et <strong>Archives</strong> s’afficheront ici.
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
                    {accepted.length} modification(s) acceptée(s)
                  </p>
                )}
              </>
            )}
          </section>
        </main>
      </div>
    </div>
  );
}
