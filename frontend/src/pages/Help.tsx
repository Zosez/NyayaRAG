import { useRef } from "react";
import { Link } from "react-router-dom";
import { Minus, Plus } from "lucide-react";
import { AccountPage, Panel } from "../components/layout/AccountPage";
import { laws } from "../components/legal/laws";

const questions = [
    ["How do I ask a legal question?", <>Open <Link to="/app/assistant">Legal Assistant</Link>, select a supported law if useful, then type your question and send it. The assistant currently shows an illustrative example.</>],
    ["Which Nepalese laws are supported?", laws.map(law => law.title).join(" · ")],
    ["Where can I verify the AI’s answer?", "Select a numbered citation to open Legal Sources. The current preview uses illustrative references. Check the original legislation before relying on a response."],
    ["Does Legal RAG save my questions?", "There is no saved conversation history. Choose New Research to clear the current conversation."],
    ["Can I rely on the answer as legal advice?", "No. Legal RAG is an academic research prototype. Consult a qualified legal professional for advice about your circumstances."],
] as const;

export default function Help() {
    const guide = useRef<HTMLDialogElement>(null);
    return <AccountPage eyebrow="Help & guidance" title="How can we help you?"
        description="Learn how to research Nepalese business law and verify the sources behind AI answers."
        note="Legal RAG is an academic research prototype. AI-generated information is not professional legal advice.">
        <Panel title="Frequently asked questions" description="Quick guidance for a more reliable research experience.">
            {questions.map(([title, answer], i) =>
                <details name="faq" key={title} open={i === 0}>
                    <summary>{title}<Plus size={16} /><Minus size={16} /></summary>
                    <p>{answer}</p>
                </details>
            )}
        </Panel>
        <div className="help-side">
            <Panel title="Getting started" description="A simple research workflow.">
                <ol>
                    <li>Ask your legal question</li>
                    <li>Read the explanation</li>
                    <li>Verify cited provisions</li>
                </ol>
            </Panel>
            <Panel title="Need more help?" description="Explore the guide or report an issue.">
                <p>For prototype feedback, missing documents, or incorrect references, contact your project team through your configured support channel.</p>
                <button onClick={() => guide.current?.showModal()}>Help & support</button>
            </Panel>
        </div>
        <dialog ref={guide} aria-label="Help and support">
            <h2>Help & support</h2>
            <p>For a missing source, note the Act, provision and citation number. For a technical issue, include the page, browser and steps to reproduce it. Remove private details before sharing with your project team.</p>
            <button onClick={() => guide.current?.close()}>Close</button>
        </dialog>
    </AccountPage>;
}
