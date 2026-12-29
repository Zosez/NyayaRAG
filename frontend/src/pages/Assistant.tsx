import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate, useOutletContext } from "react-router-dom";
import { ArrowUp, Menu, PanelRight, Plus, Scale } from "lucide-react";
import { Illustration, Sources } from "../components/legal/Illustration";
import { messages, preview, question, type Status } from "../components/legal/example";
import { laws } from "../components/legal/laws";
import "../styles/assistant.css";

interface Turn { text: string; status: Status }

export default function Assistant() {
    const { openMenu } = useOutletContext<{ openMenu: () => void }>();
    const location = useLocation();
    const navigate = useNavigate();
    const initial = location.state?.question;
    const [law, setLaw] = useState(location.state?.law ?? "all");
    const [draft, setDraft] = useState("");
    const [turns, setTurns] = useState<Turn[]>(() => initial
        ? [{ text: initial, status: "searching" }]
        : [{ text: question, status: "example" }]);
    const last = turns.at(-1);
    const pending = last?.status === "searching" || last?.status === "preparing";
    const [selected, setSelected] = useState<number | null>(initial ? null : 0);
    const [open, setOpen] = useState(!initial);
    const [wide, setWide] = useState(() => matchMedia("(min-width: 1200px)").matches);
    const dialog = useRef<HTMLDialogElement>(null);
    const input = useRef<HTMLTextAreaElement>(null);
    const center = useRef<HTMLDivElement>(null);
    const thread = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (initial) navigate(location.pathname, { replace: true, state: null });
    }, [initial, navigate, location.pathname]);

    useEffect(() => {
        const media = matchMedia("(min-width: 1200px)");
        const change = () => {
            dialog.current?.close();
            setWide(media.matches);
        };
        media.addEventListener("change", change);
        return () => media.removeEventListener("change", change);
    }, []);

    useEffect(() => {
        if (!last || !pending) return;
        const timer = setTimeout(() => {
            let status: Status;
            try {
                status = last.status === "searching" ? "preparing" : preview(last.text, law);
            } catch {
                status = "error";
            }
            setTurns(previous => [...previous.slice(0, -1), { ...last, status }]);
            if (status === "example") {
                setSelected(0);
                setOpen(true);
            }
        }, 450);
        return () => clearTimeout(timer);
    }, [last, pending, law]);

    useEffect(() => {
        const box = thread.current;
        if (turns.length > 1 && box && box.lastElementChild) box.scrollTop = (box.lastElementChild as HTMLElement).offsetTop;
    }, [turns.length, last?.status]);

    function show(index: number) {
        setSelected(index);
        if (wide) setOpen(true);
        else dialog.current?.showModal();
        requestAnimationFrame(() => {
            const card = document.querySelector<HTMLElement>(".source-panel article[aria-current=true]");
            card?.focus({ preventScroll: true });
            card?.scrollIntoView({ block: "nearest" });
        });
    }

    useEffect(() => {
        const viewport = window.visualViewport;
        const page = center.current?.parentElement;
        if (!viewport || !page) return;
        const resize = () => {
            page.style.height = viewport.scale === 1 ? viewport.height + "px" : "";
        };
        resize();
        viewport.addEventListener("resize", resize);
        return () => {
            viewport.removeEventListener("resize", resize);
            page.style.removeProperty("height");
        };
    }, []);

    const sources = <Sources selected={selected} select={setSelected}
        close={() => wide ? setOpen(false) : dialog.current?.close()} />;

    return <>
        <div className="assistant-center" ref={center}>
            <div className="assistant-bar">
                {!wide && <button aria-label="Open navigation" onClick={openMenu}><Menu /></button>}
                <div><h1>Legal AI Assistant</h1>
                    <p>AI-assisted research across selected Nepalese business laws.</p></div>
                <button className="new-research" aria-label="New Research" onClick={() => {
                    setTurns([]);
                    setLaw("all");
                    setDraft("");
                    setSelected(null);
                    setOpen(false);
                    input.current?.focus();
                }}><Plus size={17} /><span>New Research</span></button>
                <button aria-label="Toggle legal sources" onClick={() => {
                    if (wide) setOpen(!open);
                    else dialog.current?.showModal();
                }}><PanelRight size={19} /></button>
            </div>
            {turns.length ? <div className="assistant-thread" ref={thread}>
                <small>Current research</small>
                {turns.map(({ text, status }, i) => <section key={i}>
                    <p className="assistant-question">{text}</p>
                    <div className="assistant-identity">
                        <Scale size={19} />Legal RAG
                        <small>{status === "example" ? "Illustrative response" : "Research preview"}</small>
                    </div>
                    {status === "example" ? <Illustration show={show} /> :
                        <p role="status" className={i === turns.length - 1 && pending ? "thinking" : ""}>
                            {messages[status]}
                        </p>}
                </section>)}
            </div> : <div className="assistant-welcome">
                <h2>What can I help you understand?</h2>
                <p>Ask a question about the Nepalese business laws covered by Legal RAG.</p>
            </div>}
            <div className="assistant-input">
                <form onSubmit={event => {
                    event.preventDefault();
                    if (!draft.trim() || pending) return;
                    setTurns([...turns, { text: draft.trim(), status: "searching" }]);
                    setDraft("");
                    setSelected(null);
                    setOpen(false);
                    input.current?.focus();
                }}>
                    <textarea ref={input} aria-label="Legal question" placeholder="Ask a legal question or follow-up..."
                        rows={2} value={draft} onChange={event => setDraft(event.target.value)}
                        onKeyDown={event => {
                            if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                                event.preventDefault();
                                event.currentTarget.form?.requestSubmit();
                            }
                        }} />
                    <div>
                        <select aria-label="Filter by law" disabled={pending} value={law} onChange={event => setLaw(event.target.value)}>
                            <option value="all">All Supported Laws</option>
                            {laws.map(item => <option value={item.slug} key={item.slug}>{item.title}</option>)}
                        </select>
                        <button aria-label="Send question" disabled={pending}><ArrowUp size={20} /></button>
                    </div>
                </form>
                <p>AI-generated information may be inaccurate. Verify legal sources before relying on an answer.</p>
            </div>
        </div>
        {wide ? open && sources : <dialog className="source-drawer" ref={dialog} aria-label="Legal Sources"
            onClick={event => { if (event.target === event.currentTarget) dialog.current?.close(); }}>
            {sources}
        </dialog>}
    </>;
}
