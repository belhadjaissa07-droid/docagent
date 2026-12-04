export default function IssuesPanel({ conflicts = [], missing = [], claims = [] }) {
  const empty = !conflicts.length && !missing.length;

  return (
    <div className="panel-block">
      <h2 className="panel-title">Bureau d&apos;authentification</h2>
      <p className="panel-hint">Fake news, contradictions et lacunes dans les archives</p>

      {empty && (
        <p className="empty-line">Aucun conflit signalé pour ce passage.</p>
      )}

      <ul className="stack-sm">
        {conflicts.map((c) => (
          <li key={c.id} className="issue issue-warn">
            <span className="issue-label">Conflit</span>
            <p>{c.message}</p>
            {!!c.sources?.length && (
              <p className="issue-sources">{c.sources.join(" · ")}</p>
            )}
          </li>
        ))}
        {missing.map((m) => (
          <li key={m.id} className="issue issue-info">
            <span className="issue-label">Manque</span>
            <p>{m.message}</p>
          </li>
        ))}
      </ul>

      {!!claims.length && (
        <div className="claims">
          <h3 className="sub-title">Claims retenues</h3>
          <ul className="stack-sm">
            {claims.map((c) => (
              <li key={c.id} className="claim">
                <div className="claim-meta">
                  <span>{c.event_date || "date ?"}</span>
                  <span className={`conf conf-${c.confidence}`}>{c.confidence}</span>
                </div>
                <p>{c.statement}</p>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
