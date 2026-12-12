
import type { InputHTMLAttributes } from "react";

import "./FormInput.css";

interface FormInputProps
    extends InputHTMLAttributes<HTMLInputElement> {

    label: string;
    id: string;
    error?: string;
}

export default function FormInput({
    label,
    id,
    error,
    ...inputProps
}: FormInputProps) {

    return (
        <div className="form-input-group">

            <label
                className="form-input-label"
                htmlFor={id}
            >
                {label}
            </label>

            <input
                {...inputProps}
                id={id}
                className={`form-input ${error ? "invalid" : ""}`}
                aria-invalid={Boolean(error)}
                aria-describedby={
                    error ? `${id}-error` : undefined
                }
            />

            {error && (
                <p
                    id={`${id}-error`}
                    className="form-input-error"
                >
                    {error}
                </p>
            )}

        </div>
    );
}
