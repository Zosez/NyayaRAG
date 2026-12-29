import { Link } from "react-router-dom";
import { ArrowRight, ArrowUpRight, Info } from "lucide-react";
import LegalSearch from "../components/legal/LegalSearch";

import { laws } from "../components/legal/laws";

export default function Dashboard() {
    return <>
        <div className="research-intro">
            <p>Your legal research workspace</p>
            <h1>What would you like to understand today?</h1>
            <p>Explore Nepalese business legislation with AI-powered explanations supported by legal sources.</p>
        </div>
        <LegalSearch laws={laws} />
        <section className="research-laws">
            <div>
                <h2>Explore Supported Laws</h2>
                <Link to="/app/library">View Library <ArrowRight size={16} /></Link>
            </div>
            <div className="law-grid">
                {laws.map(({ title, slug, icon: Icon, description }) =>
                    <Link key={slug} to={"/app/library/" + slug}>
                        <Icon size={23} />
                        <div><h3>{title}</h3><p>{description}</p></div>
                        <ArrowUpRight size={17} />
                    </Link>
                )}
            </div>
        </section>
        <footer><Info size={15} />Legal RAG is an academic research prototype. AI-generated information is not professional legal advice.</footer>
    </>;
}
