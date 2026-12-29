
import { useState } from "react";
import type { FormEvent } from "react";

import { signIn, errorMessage } from "../../api/auth";
import { Link, useNavigate } from "react-router-dom";

import FormInput from "./FormInput";

import "./RegisterForm.css";


interface RegistrationData {
    fullName: string;
    email: string;
    password: string;
    confirmPassword: string;
    acceptedDisclaimer: boolean;
}

type RegistrationErrors = Partial<
    Record<keyof RegistrationData, string>
>;


const initialForm: RegistrationData = {
    fullName: "",
    email: "",
    password: "",
    confirmPassword: "",
    acceptedDisclaimer: false,
};


export default function RegisterForm() {

    const [form, setForm] =
        useState<RegistrationData>(initialForm);

    const [errors, setErrors] =
        useState<RegistrationErrors>({});

    const [message, setMessage] =
        useState("");


    function updateField<K extends keyof RegistrationData>(
        field: K,
        value: RegistrationData[K]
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


    function validateForm(): RegistrationErrors {

        const newErrors: RegistrationErrors = {};

        if (!form.fullName.trim()) {
            newErrors.fullName =
                "Please enter your full name.";
        }

        if (!form.email.trim()) {
            newErrors.email =
                "Please enter your email address.";
        }

        else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(
            form.email.trim()
        )) {
            newErrors.email =
                "Please enter a valid email address.";
        }

        if (form.password.length < 8) {
            newErrors.password =
                "Password must contain at least 8 characters.";
        }

        if (!form.confirmPassword) {
            newErrors.confirmPassword =
                "Please confirm your password.";
        }

        else if (form.password !== form.confirmPassword) {
            newErrors.confirmPassword =
                "Passwords do not match.";
        }

        if (!form.acceptedDisclaimer) {
            newErrors.acceptedDisclaimer =
                "Please acknowledge the legal disclaimer.";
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
            await signIn("register", form);
            navigate("/app/dashboard", { replace: true });
        } catch (error) {
            setMessage(errorMessage(error));
        } finally {
            setBusy(false);
        }
    }


    return (
        <form
            className="register-form"
            onSubmit={handleSubmit}
            noValidate
        >

            <FormInput
                id="fullName"
                name="fullName"
                label="Full name"
                type="text"
                placeholder="Your full name"
                autoComplete="name"
                required

                value={form.fullName}

                onChange={event =>
                    updateField(
                        "fullName",
                        event.target.value
                    )
                }

                error={errors.fullName}
            />


            <FormInput
                id="email"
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


            <div className="register-password-row">

                <FormInput
                    id="password"
                    name="password"
                    label="Password"
                    type="password"
                    placeholder="Min. 8 characters"
                    autoComplete="new-password"
                    minLength={8}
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


                <FormInput
                    id="confirmPassword"
                    name="confirmPassword"
                    label="Confirm"
                    type="password"
                    placeholder="Repeat password"
                    autoComplete="new-password"
                    required

                    value={form.confirmPassword}

                    onChange={event =>
                        updateField(
                            "confirmPassword",
                            event.target.value
                        )
                    }

                    error={errors.confirmPassword}
                />

            </div>


            <div className="register-disclaimer-group">

                <label className="register-disclaimer">

                    <input
                        id="acceptedDisclaimer"
                        name="acceptedDisclaimer"
                        type="checkbox"
                        required
                        checked={form.acceptedDisclaimer}
                        aria-invalid={
                            Boolean(errors.acceptedDisclaimer)
                        }
                        aria-describedby={
                            errors.acceptedDisclaimer
                                ? "disclaimer-error"
                                : undefined
                        }

                        onChange={event =>
                            updateField(
                                "acceptedDisclaimer",
                                event.target.checked
                            )
                        }
                    />

                    <span>
                        I understand this is an academic
                        prototype, not legal advice.
                    </span>

                </label>

                {errors.acceptedDisclaimer && (
                    <p
                        id="disclaimer-error"
                        className="form-input-error"
                    >
                        {errors.acceptedDisclaimer}
                    </p>
                )}

            </div>


            <button
                type="submit" disabled={busy}
                className="register-submit"
            >
                Create Account

                <span aria-hidden="true">
                    ↗
                </span>
            </button>


            {message && (
                <p
                    className="register-message"
                    role="status"
                >
                    {message}
                </p>
            )}


            <p className="register-signin">

                Already registered?{" "}

                <Link to="/login">
                    Sign in
                </Link>

            </p>

        </form>
    );
}
