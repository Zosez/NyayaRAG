
export default function AuthVisual() {
    return (
        <aside
            className="auth-visual"
            aria-hidden="true"
        >

            <div className="auth-image-wrapper">

                <img
                    className="auth-image"
                    src="/images/register-justice.webp"
                    alt=""
                    fetchPriority="high"
                />

            </div>

            <div className="auth-image-overlay" />

            <div className="auth-caption">

                <span className="auth-caption-line" />

                <p>
                    Research-backed answers.
                    Traceable legal sources.
                </p>

            </div>

        </aside>
    );
}
