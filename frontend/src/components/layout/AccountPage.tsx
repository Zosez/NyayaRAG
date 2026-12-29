import type { ReactNode } from "react";
import "../../styles/account.css";

export function AccountPage({ eyebrow, title, description, note, children }: {
    eyebrow: string;
    title: string;
    description: string;
    note: string;
    children: ReactNode;
}) {
    return <>
        <div className="account-intro">
            <small>{eyebrow}</small>
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        <div className="account-grid">{children}</div>
        <p className="account-note">{note}</p>
    </>;
}

export function Panel({ title, description, children }: {
    title: string;
    description: string;
    children: ReactNode;
}) {
    return <section className="account-panel">
        <h2>{title}</h2>
        <p>{description}</p>
        {children}
    </section>;
}
