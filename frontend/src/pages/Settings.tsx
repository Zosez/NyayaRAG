import { Link } from "react-router-dom";
import { ArrowUpRight, ShieldCheck } from "lucide-react";
import { AccountPage, Panel } from "../components/layout/AccountPage";

export default function Settings() {
    return <AccountPage eyebrow="Account preferences" title="Make the workspace yours."
        description="Review your reading preferences and account security."
        note="Preferences and password changes are currently unavailable in this prototype.">
        <Panel title="Research preferences" description="Choose how you explore supported legislation.">
            <label>Preferred interface language<input readOnly value="English" /></label>
            <label>Legal text presentation<input readOnly value="Show original legal text with references" /></label>
        </Panel>
        <Panel title="Account security" description="Manage access to your account.">
            <h3>Password</h3>
            <p>Update your password to keep your account secure.</p>
            <button disabled>Change password</button>
        </Panel>
        <Panel title="Privacy & research data" description="Clear expectations for your research sessions.">
            <div className="privacy-info">
                <ShieldCheck size={21} />
                <div>Legal RAG is designed without a permanent query-history interface.
                    <p>Session questions may be used to provide follow-up context while you are researching. Do not enter confidential or sensitive legal information.</p>
                </div>
            </div>
        </Panel>
        <Panel title="About Legal RAG" description="Academic legal research prototype.">
            <small>Supported legislation</small>
            <p>Four Nepalese business law Acts</p>
            <Link to="/about">Learn about the project <ArrowUpRight size={15} /></Link>
        </Panel>
    </AccountPage>;
}
