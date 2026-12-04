export default function SynthesisPanel({ job }) {
  const events = job?.final?.events?.length
    ? job.final.events
    : job?.draft?.events || [];
  const title = job?.final?.title || job?.draft?.title || "Synthèse";
  const summary = job?.final?.summary || job?.draft?.summary || "";
  const markdown = job?.final?.markdown || "";

  return (
    <div className="panel-block">
      <h2 className="panel-title">Parcours d&apos;exposition</h2>
      <p className="panel-hint">Cartels simples pour le public — sortie Drafter / Reviewer</p>

      <article className="synth">
        <h3>{title}</h3>
        {summary && <p className="synth-summary">{summary}</p>}

        <ul className="events">
          {events.map((ev, i) => (
            <li key={`${ev.title}-${i}`} className="event">
              <div className="event-date">{ev.date || "—"}</div>
              <div>
                <h4>{ev.title}</h4>
                <p>{ev.text}</p>
                {!!ev.sources?.length && (
                  <p className="event-src">{ev.sources.join(" · ")}</p>
                )}
              </div>
            </li>
          ))}
        </ul>

        {markdown && (
          <details className="md-preview">
            <summary>Markdown brut</summary>
            <pre>{markdown}</pre>
          </details>
        )}
      </article>
    </div>
  );
}
