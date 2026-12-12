
import LoginForm from "../components/auth/LoginForm";

import "./LoginPage.css";

export default function LoginPage() {

    return (
        <section
            className="login-page"
            aria-labelledby="login-heading"
        >

            <div className="login-eyebrow">

                <span className="login-eyebrow-line" />

                <span>Welcome back</span>

            </div>


            <h1
                id="login-heading"
                className="login-heading"
            >

                <span className="login-heading-line">
                    SIGN IN
                </span>

                <span className="login-heading-line">

                    TO YOUR{" "}

                    <em className="login-heading-serif">
                        research.
                    </em>

                </span>

            </h1>


            <p className="login-description">

                Continue exploring Nepalese business
                legislation with clear, source-grounded
                answers.

            </p>


            <LoginForm />

        </section>
    );
}
