export default function SourcesPanel({ ragHits = [], webHits = [] }) {
  return (
    <div className="panel-block">
      <h2 className="panel-title">Archives</h2>
      <p className="panel-hint">Documents indexés et sources web</p>

      <h3 className="sub-title">Documents</h3>
      <ul className="stack-sm">
        {!ragHits.length && <li className="empty-line">Aucun passage RAG.</li>}
        {ragHits.map((h, i) => (
          <li key={`rag-${i}`} className="source">
            <div className="source-meta">
              <span>{h.source}</span>
              {h.page != null && <span>p.{h.page}</span>}
              {h.score != null && <span>{Math.round(h.score * 100)}%</span>}
            </div>
            <p>{h.text}</p>
          </li>
        ))}
      </ul>

      <h3 className="sub-title">Web</h3>
      <ul className="stack-sm">
        {!webHits.length && <li className="empty-line">Aucun résultat web.</li>}
        {webHits.map((h, i) => (
          <li key={`web-${i}`} className="source">
            <a href={h.url} target="_blank" rel="noreferrer">
              {h.title}
            </a>
            <p>{h.snippet}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
