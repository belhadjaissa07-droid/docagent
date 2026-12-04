/** Offline mock so the UI is demo-able before backend agents are ready. */

export const MOCK_JOB = {
  job_id: "mock-demo-001",
  query: "Événements clés en Europe entre 2006 et 2026",
  source_text: "",
  user_intent: "full_pipeline",
  analysis: {
    language: "fr",
    outline: ["Contexte", "Événements majeurs", "Synthèse"],
    entities: ["Europe", "2008", "2015", "2020", "2022"],
  },
  rag_hits: [
    {
      text: "La crise financière de 2008 a fragilisé plusieurs banques européennes.",
      source: "sample_history.md",
      page: 1,
      score: 0.86,
    },
  ],
  web_hits: [
    {
      title: "Crise de 2008 — aperçu",
      url: "https://example.com/2008",
      snippet: "Propagation de la crise des subprimes vers l'Europe.",
    },
  ],
  claims: [
    {
      id: "c1",
      event_date: "2008",
      statement: "La crise financière de 2008 a touché l'économie européenne.",
      confidence: "high",
      sources: ["sample_history.md", "https://example.com/2008"],
    },
    {
      id: "c2",
      event_date: "2020-03",
      statement: "La COVID-19 a été caractérisée comme pandémie en mars 2020.",
      confidence: "high",
      sources: ["sample_history.md"],
    },
  ],
  conflicts: [
    {
      id: "x1",
      type: "contradiction",
      message: "Une source web indique 2007 comme début ; le PDF parle de 2008.",
      sources: ["sample_history.md", "https://example.com/2008"],
    },
  ],
  missing: [
    {
      id: "m1",
      message: "Le lieu précis (pays) n'est pas toujours indiqué pour 2015.",
    },
  ],
  draft: {
    title: "Événements clés en Europe (2006–2026)",
    summary: "Voici une première synthèse des faits principaux.",
    events: [
      {
        date: "2008",
        title: "Crise financière",
        text: "La crise part des États-Unis et touche l'Europe.",
        sources: ["sample_history.md"],
      },
      {
        date: "2020-03",
        title: "Pandémie COVID-19",
        text: "La pandémie change le quotidien en Europe.",
        sources: ["sample_history.md"],
      },
    ],
  },
  edits: [
    {
      id: "e1",
      type: "replace",
      before: "Voici une première synthèse des faits principaux.",
      after: "Voici les faits principaux, écrits simplement.",
      rationale: "simplification",
    },
    {
      id: "e2",
      type: "replace",
      before: "La crise part des États-Unis et touche l'Europe.",
      after: "La crise commence aux États-Unis, puis touche l'Europe.",
      rationale: "clarté",
    },
  ],
  final: {
    title: "Événements clés en Europe (2006–2026)",
    summary: "Voici les faits principaux, écrits simplement.",
    events: [
      {
        date: "2008",
        title: "Crise financière",
        text: "La crise commence aux États-Unis, puis touche l'Europe.",
        sources: ["sample_history.md"],
      },
      {
        date: "2020-03",
        title: "Pandémie COVID-19",
        text: "La pandémie change le quotidien en Europe.",
        sources: ["sample_history.md"],
      },
    ],
    markdown:
      "# Événements clés en Europe (2006–2026)\n\nVoici les faits principaux, écrits simplement.\n\n## Événements clés\n\n- **2008** — **Crise financière**: La crise commence aux États-Unis, puis touche l'Europe.\n- **2020-03** — **Pandémie COVID-19**: La pandémie change le quotidien en Europe.\n",
    accepted_edit_ids: [],
  },
};
