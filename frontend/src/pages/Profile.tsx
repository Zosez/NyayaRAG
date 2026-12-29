import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";
import { useUser } from "../api/auth";
import { AccountPage, Panel } from "../components/layout/AccountPage";

export default function Profile() {
    const user = useUser();
    if (!user) return null;
    const name = user.fullName || user.email;
    return <AccountPage eyebrow="Your account" title="Your profile, all in one place."
        description="Manage the details associated with your Legal RAG account."
        note="Your account is for research access. Legal RAG is an academic prototype, not a legal advisory service.">
        <section className="account-panel profile-summary">
            <span aria-hidden="true">{name.charAt(0).toUpperCase()}</span>
            <div>
                <h2>{name}</h2>
                <p>Legal RAG account</p>
                <p>Profile and photo updates are currently unavailable.</p>
            </div>
            <button disabled>Change photo</button>
        </section>
        <Panel title="Personal information" description="View the information linked to your account.">
            <div className="profile-fields">
                <label>Full name<input readOnly value={user.fullName} placeholder="Your name" /></label>
                <label>Email address<input readOnly type="email" value={user.email} /></label>
                <label>Organization (optional)<input disabled placeholder="Organization or institution" /></label>
                <label>Professional role (optional)<input disabled placeholder="Student, researcher, professional…" /></label>
            </div>
            <div className="profile-save"><button disabled>Save Changes</button></div>
        </Panel>
        <Panel title="Account & privacy" description="Your research, your control.">
            <dl className="profile-details">
                <dt>Account email</dt><dd>{user.email}</dd>
                <dt>Private research</dt><dd>Research questions are not displayed in a saved conversation history.</dd>
            </dl>
            <Link to="/app/settings">Manage your preferences <ArrowUpRight size={15} /></Link>
        </Panel>
    </AccountPage>;
}
