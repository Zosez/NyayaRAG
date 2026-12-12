
import RegisterForm from "../components/auth/RegisterForm";

import "./RegisterPage.css";

export default function RegisterPage() {

    return (
        <section
            className="register-page"
            aria-labelledby="register-heading"
        >

            <div className="register-eyebrow">

                <span className="register-eyebrow-line" />

                <span>
                    Create your account
                </span>

            </div>


            <h1
                id="register-heading"
                className="register-heading"
            >

                <span className="register-heading-line">
                    BEGIN YOUR
                </span>

                <span className="register-heading-line">

                    <span className="register-heading-accent">
                        LEGAL
                    </span>

                    {" "}

                    <em className="register-heading-serif">
                        research.
                    </em>

                </span>

            </h1>


            <p className="register-description">

                Register to explore Nepalese business laws
                with traceable legal sources.

            </p>


            <RegisterForm />

        </section>
    );
}
