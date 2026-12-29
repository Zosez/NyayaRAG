
import { useState } from "react";
import type { FormEvent } from "react";

import { signIn, errorMessage } from "../../api/auth";
import { Link, useNavigate } from "react-router-dom";

import FormInput from "./FormInput";

import "./LoginForm.css";


interface LoginData {
    email: string;
    password: string;
    rememberMe: boolean;
}


type LoginErrors = Partial<
    Record<keyof LoginData, string>
>;


const initialForm: LoginData = {
    email: "",
    password: "",
    rememberMe: false,
};


export default function LoginForm() {

    const [form, setForm] =
        useState<LoginData>(initialForm);

    const [errors, setErrors] =
        useState<LoginErrors>({});

    const [message, setMessage] =
        useState("");


    function updateField<K extends keyof LoginData>(
        field: K,
        value: LoginData[K]
    ) {

        setForm(previous => ({
            ...previous,
            [field]: value,
        }));

        setErrors(previous => ({
            ...previous,
            [field]: undefined,
        }));

        setMessage("");
    }


    function validateForm(): LoginErrors {

        const newErrors: LoginErrors = {};


        if (!form.email.trim()) {

            newErrors.email =
                "Please enter your email address.";

        } else if (
            !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(
                form.email.trim()
            )
        ) {

            newErrors.email =
                "Please enter a valid email address.";
        }


        if (!form.password) {

            newErrors.password =
                "Please enter your password.";
        }


        return newErrors;
    }


    const navigate = useNavigate();
    const [busy, setBusy] = useState(false);

    async function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {

        event.preventDefault();

        const validationErrors = validateForm();

        setErrors(validationErrors);
        setMessage("");


        if (Object.keys(validationErrors).length > 0) {
            return;
        }


        if (busy) return;
        setBusy(true);
        try {
            await signIn("login", form);
            navigate("/app/dashboard", { replace: true });
        } catch (error) {
            setMessage(errorMessage(error));
        } finally {
            setBusy(false);
        }
    }


    return (
        <form
            className="login-form"
            onSubmit={handleSubmit}
            noValidate
        >

            <FormInput
                id="login-email"
                name="email"
                label="Email"
                type="email"
                placeholder="you@example.com"
                autoComplete="email"
                required

                value={form.email}

                onChange={event =>
                    updateField(
                        "email",
                        event.target.value
                    )
                }

                error={errors.email}
            />


            <FormInput
                id="login-password"
                name="password"
                label="Password"
                type="password"
                placeholder="Enter your password"
                autoComplete="current-password"
                required

                value={form.password}

                onChange={event =>
                    updateField(
                        "password",
                        event.target.value
                    )
                }

                error={errors.password}
            />


            <div className="login-options">

                <label className="login-remember">

                    <input
                        id="rememberMe"
                        name="rememberMe"
                        type="checkbox"

                        checked={form.rememberMe}

                        onChange={event =>
                            updateField(
                                "rememberMe",
                                event.target.checked
                            )
                        }
                    />

                    <span>
                        Keep me signed in
                    </span>

                </label>


                <Link
                    to="/forgot-password"
                    className="login-forgot"
                >
                    Forgot password?
                </Link>

            </div>


            <button
                type="submit" disabled={busy}
                className="login-submit"
            >

                Sign In

                <span aria-hidden="true">
                    ↗
                </span>

            </button>


            {message && (

                <p
                    className="login-message"
                    role="status"
                >
                    {message}
                </p>

            )}


            <p className="login-register">

                New to Nyaya RAG?{" "}

                <Link to="/register">
                    Create an account
                </Link>

            </p>

        </form>
    );
}
