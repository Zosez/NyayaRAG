import { useEffect, useRef, useState } from "react";
import { Link, Navigate, NavLink, Outlet, useLocation } from "react-router-dom";
import {
    BookOpen, CircleHelp, LayoutDashboard, LogOut, Menu, MessageSquareText,
    Scale, Settings, UserRound, X,
} from "lucide-react";
import { signOut, useUser } from "../../api/auth";
import "../../styles/dashboard.css";

const groups = [
    { title: "Workspace", items: [
        { path: "dashboard", label: "Dashboard", icon: LayoutDashboard },
        { path: "assistant", label: "Legal Assistant", icon: MessageSquareText },
        { path: "library", label: "Legal Library", icon: BookOpen },
    ] },
    { title: "Account", items: [
        { path: "profile", label: "My Profile", icon: UserRound },
        { path: "settings", label: "Settings", icon: Settings },
        { path: "help", label: "Help", icon: CircleHelp },
    ] },
];

function Identity({ name }: { name: string }) {
    const initials = name.trim().split(/\s+/).slice(0, 2).map(part => part[0]).join("");
    return <Link className="workspace-user" to="/app/profile" title={name}>
        <span aria-hidden="true">{initials.toUpperCase()}</span>
        <strong>{name}</strong>
    </Link>;
}

function Sidebar({ name, close }: { name: string; close?: () => void }) {
    const [failed, setFailed] = useState(false);
    return <div className="workspace-sidebar">
        <div className="workspace-brand">
            <Link to="/"><Scale size={32} />NyayaRAG</Link>
            {close && <button aria-label="Close navigation" onClick={close}><X /></button>}
        </div>
        <nav aria-label="Application">
            {groups.map(group => <section key={group.title}>
                <h2>{group.title}</h2>
                {group.items.map(({ path, label, icon: Icon }) =>
                    <NavLink to={"/app/" + path} key={path} onClick={close}>
                        <Icon size={19} />{label}
                    </NavLink>
                )}
            </section>)}
        </nav>
        <div className="workspace-account">
            <Identity name={name} />
            <button onClick={() => signOut().catch(() => setFailed(true))}>
                <LogOut size={17} />Sign Out
            </button>
            {failed && <p role="alert">Sign out failed. Try again.</p>}
        </div>
    </div>;
}

export default function DashboardLayout() {
    const user = useUser();
    const drawer = useRef<HTMLDialogElement>(null);
    const { pathname } = useLocation();
    const current = groups.flatMap(group => group.items)
        .find(item => pathname.startsWith("/app/" + item.path));

    useEffect(() => {
        drawer.current?.close();
        const wide = matchMedia("(min-width: 1200px)");
        const close = () => drawer.current?.close();
        wide.addEventListener("change", close);
        return () => wide.removeEventListener("change", close);
    }, [pathname]);

    if (!user) return <Navigate to="/login" replace />;
    const name = user.fullName || user.email;
    return <div className={groups[1].items.some(item => item === current) ? "workspace account-view" : "workspace"}>
        <aside><Sidebar name={name} /></aside>
        <dialog ref={drawer} aria-label="Navigation" onClick={event => {
            if (event.target === event.currentTarget) drawer.current?.close();
        }}>
            <Sidebar name={name} close={() => drawer.current?.close()} />
        </dialog>
        {current?.path !== "assistant" && <header>
            <button aria-label="Open navigation" onClick={() => drawer.current?.showModal()}>
                <Menu />
            </button>
            {current?.label}
            <Identity name={name} />
        </header>}
        <main className={current?.path === "assistant" ? "assistant" : undefined}>
            <Outlet context={{ openMenu: () => drawer.current?.showModal() }} />
        </main>
    </div>;
}
