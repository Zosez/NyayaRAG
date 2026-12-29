import { useState } from "react";
import { BookOpen, Copy, X } from "lucide-react";
import { intro, note, references } from "./example";
import { laws } from "./laws";

export function Illustration({ show }: { show: (index: number) => void }) {
    const [label, setLabel] = useState("Copy Answer");
    async function copy() {
        const points = references.map((item, i) => (i + 1) + ". " + item.title + " — " + item.detail);
        try {
            await navigator.clipboard.writeText(["Illustrative response", intro, ...points, note].join("\n\n"));
            setLabel("Copied");
        } catch {
            setLabel("Copy unavailable");
        }
    }
    return <>
        <p>{intro}</p>
        <h2>Key areas to review</h2>
        <ol>{references.map((item, i) => <li key={item.title}>
            <span>0{i + 1}</span>
            <div><strong>{item.title}</strong><p>{item.detail}</p></div>
            <button aria-label={"Show source " + (i + 1)} onClick={() => show(i)}>[{i + 1}]</button>
        </li>)}</ol>
        <p className="answer-note">{note}</p>
        <div className="answer-tools">
            <button onClick={copy} aria-live="polite"><Copy size={15} />{label}</button>
            <button onClick={() => show(0)}><BookOpen size={15} />View Sources</button>
        </div>
    </>;
}

export function Sources({ selected, close, select }: {
    selected: number | null;
    close: () => void;
    select: (index: number) => void;
}) {
    const [expanded, setExpanded] = useState<number | null>(null);
    return <section className="source-panel" aria-label="Legal Sources">
        <div className="source-heading">
            <button aria-label="Close sources" onClick={close}><X size={18} /></button>
            <h2>Legal Sources</h2>
            <p>References supporting this response</p>
        </div>
        <div className="source-list">
            {selected === null ? <p>No references available for this question.</p> :
                references.map((item, i) =>
                    <article key={item.topic} aria-current={selected === i} tabIndex={-1}>
                        <small>Source 0{i + 1}</small>
                        <h3>{laws[0].title}</h3>
                        <p>{item.topic}</p>
                        <p>{item.excerpt}</p>
                        <button aria-expanded={expanded === i} onClick={() => {
                            select(i);
                            setExpanded(expanded === i ? null : i);
                        }}>View Original Provision ↗</button>
                        {expanded === i && <p role="status">Illustrative source only. The original provision has not been retrieved.</p>}
                    </article>)}
            <p>Original Nepali provisions supported.<br />Verify source text and citation alignment.</p>
        </div>
    </section>;
}
