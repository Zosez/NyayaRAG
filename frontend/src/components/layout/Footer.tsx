
import { Link } from "react-router-dom";
import "./Footer.css";

export default function Footer() {

    return (
        <footer className="footer">

            <div className="footer-container">

                <p>
                    © {new Date().getFullYear()} Nyaya RAG
                </p>

                <p>
                    Academic Research Prototype
                    <span className="footer-separator"> · </span>

                    <Link to="/disclaimer">
                        Not Legal Advice
                    </Link>
                </p>

            </div>

        </footer>
    );
}
