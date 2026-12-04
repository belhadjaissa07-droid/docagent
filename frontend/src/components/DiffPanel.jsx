export default function DiffPanel({ edits = [], accepted, onToggle, onAcceptAll, onRejectAll }) {
  return (
    <div className="panel-block">
      <div className="panel-head">
        <div>
          <h2 className="panel-title">Atelier de restauration</h2>
          <p className="panel-hint">Comparer l&apos;ancien cartel et la version restaurée — valider avant accrochage</p>
        </div>
        {!!edits.length && (
          <div className="btn-row">
            <button type="button" className="btn btn-ghost" onClick={onAcceptAll}>
              Tout accepter
            </button>
            <button type="button" className="btn btn-ghost" onClick={onRejectAll}>
              Tout refuser
            </button>
          </div>
        )}
      </div>

      {!edits.length && <p className="empty-line">Aucune modification proposée.</p>}

      <ul className="stack-md">
        {edits.map((e) => {
          const on = accepted.includes(e.id);
          return (
            <li key={e.id} className={`diff-item ${on ? "diff-on" : ""}`}>
              <p className="diff-before">{e.before}</p>
              <p className="diff-after">{e.after}</p>
              <div className="diff-foot">
                <span className="diff-why">{e.rationale || "correction"}</span>
                <label className="check">
                  <input type="checkbox" checked={on} onChange={() => onToggle(e.id)} />
                  Accepter
                </label>
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
