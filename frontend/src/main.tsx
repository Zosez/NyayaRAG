
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

// Inter
import "@fontsource/inter/400.css";
import "@fontsource/inter/500.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/700.css";

// Libre Bodoni Bold
import "@fontsource/libre-bodoni/700.css";

// Instrument Serif Italic
import "@fontsource/instrument-serif/400-italic.css";

// Nepali Language Support
import "@fontsource/noto-sans-devanagari/400.css";

// Global Styles
import "./styles/global.css";

import App from "./App";

import { restore } from "./api/auth";

await restore();

createRoot(document.getElementById("root")!).render(
    <StrictMode>
        <App />
    </StrictMode>
);
