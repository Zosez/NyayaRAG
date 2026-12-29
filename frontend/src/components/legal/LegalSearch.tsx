import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, ArrowUpRight, BookOpen, ChevronDown } from "lucide-react";

const suggestions = [
    "How can I register a private company in Nepal?",
    "What are an employer's obligations under the Labour Act?",
    "What income tax provisions apply to businesses?",
];

export default function LegalSearch({ laws }: { laws: { title: string; slug: string }[] }) {
    const navigate = useNavigate();
    const field = useRef<HTMLTextAreaElement>(null);
    const [question, setQuestion] = useState("");
    const [law, setLaw] = useState("all");

    return <>
        <form className="research-form" onSubmit={event => {
            event.preventDefault();
            if (!question.trim()) {
                field.current?.focus();
                return;
            }
            navigate("/app/assistant", { state: { question: question.trim(), law } });
        }}>
            <textarea aria-label="Legal question" required ref={field} rows={2}
                placeholder="Ask a question about Nepalese business law..."
                value={question} onChange={event => setQuestion(event.target.value)}
                onKeyDown={event => {
                    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
                        event.preventDefault();
                        event.currentTarget.form?.requestSubmit();
                    }
                }} />
            <div>
                <label>
                    <BookOpen size={16} />
                    <select aria-label="Filter by law" value={law} onChange={event => setLaw(event.target.value)}>
                        <option value="all">All Supported Laws</option>
                        {laws.map(item => <option key={item.slug} value={item.slug}>{item.title}</option>)}
                    </select>
                    <ChevronDown size={16} />
                </label>
                <button>Start Research <ArrowRight size={17} /></button>
            </div>
        </form>
        <section className="research-suggestions">
            <h2>Not sure where to start?</h2>
            <div>{suggestions.map(text =>
                <button key={text} onClick={() => {
                    setQuestion(text);
                    field.current?.focus();
                }}>{text}<ArrowUpRight size={16} /></button>
            )}</div>
        </section>
    </>;
}
