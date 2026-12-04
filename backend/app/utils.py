from .schemas.contract import Draft


def draft_to_markdown(d: Draft) -> str:
    lines = [f"# {d.title}", "", d.summary, ""]
    for e in d.events:
        badge = "Souvenir du futur" if e.reality == "CANON_FICTION" else "Fait vérifié"
        lines.append(f"## {e.date} — {e.title} _({badge})_")
        lines.append(e.text)
        if e.sources:
            lines.append("Sources : " + ", ".join(s.ref for s in e.sources))
        lines.append("")
    return "\n".join(lines)
