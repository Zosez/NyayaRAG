
import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import "./Navbar.css";
import { useUser, signOut } from "../../api/auth";

export default function Navbar() {

    const [menuOpen, setMenuOpen] = useState(false);

    const user = useUser();
    const [failed, setFailed] = useState(false);

    async function logout() {
        setFailed(false);
        try {
            await signOut();
            closeMenu();
        } catch {
            setFailed(true);
        }
    }

    const closeMenu = () => setMenuOpen(false);

    return (
        <header className="navbar">

            <div className="navbar-container">

                <Link
                    to="/"
                    className="navbar-logo"
                    onClick={closeMenu}
                >
                    Nyaya RAG
                </Link>

                <button
                    type="button"
                    className="navbar-toggle"
                    aria-label="Toggle navigation"
                    aria-expanded={menuOpen}
                    aria-controls="navbar-menu"
                    onClick={() => setMenuOpen(!menuOpen)}
                >
                    {menuOpen ? "✕" : "☰"}
                </button>

                <nav
                    id="navbar-menu"
                    aria-label="Main navigation"
                    className={`navbar-menu ${menuOpen ? "open" : ""}`}
                >

                    <div className="navbar-links">

                        <NavLink to="/" end onClick={closeMenu}>
                            Home
                        </NavLink>

                        <NavLink to="/about" onClick={closeMenu}>
                            About
                        </NavLink>

                        <NavLink to="/laws" onClick={closeMenu}>
                            Supported Laws
                        </NavLink>

                        {user ? <NavLink to="/app/dashboard" onClick={closeMenu}>Dashboard</NavLink> : (
                            <NavLink to="/login" onClick={closeMenu}>Login</NavLink>
                        )}

                    </div>

                    {failed && <span role="alert">Sign out failed. Try again.</span>}
                    {user ? (
                        <button type="button" className="navbar-cta" onClick={logout}>
                            Sign out
                        </button>
                    ) : (
                        <Link to="/register" className="navbar-cta" onClick={closeMenu}>
                            Get Started
                        </Link>
                    )}

                </nav>

            </div>

        </header>
    );
}
