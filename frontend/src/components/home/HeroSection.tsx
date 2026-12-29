
import { Link } from "react-router-dom";
import "./HeroSection.css";
import { useUser } from "../../api/auth";

export default function HeroSection() {
    const user = useUser();

    return (
        <section className="hero">

            <div className="hero-content">

                <h1 className="hero-title">

                    <span className="hero-line">
                        NEPALESE
                    </span>

                    <span className="hero-line">
                        BUSINESS{" "}
                        <em className="hero-law">
                            Law.
                        </em>
                    </span>

                    <span className="hero-line hero-accent">
                        MADE
                    </span>

                    <span className="hero-line">
                        UNDERSTANDABLE.
                    </span>

                </h1>

                <p className="hero-description">
                    Explore Nepalese business legislation through
                    intelligent legal research, with clear
                    explanations grounded in legal sources.
                </p>

                <div className="hero-actions">

                    {!user && (<Link
                        to="/register"
                        className="hero-button hero-button-primary"
                    >
                        Get Started
                    </Link>)}

                    <Link
                        to="/laws"
                        className="hero-button hero-button-secondary"
                    >
                        Explore Laws
                    </Link>

                </div>

            </div>

        </section>
    );
}
