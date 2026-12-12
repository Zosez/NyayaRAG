
import {
    BrowserRouter,
    Routes,
    Route,
    Link
} from "react-router-dom";

import PublicLayout from "./components/layout/PublicLayout";
import HomePage from "./pages/HomePage";

function PlaceholderPage({ title }: { title: string }) {
    return (
        <section
            className="container"
            style={{ paddingBlock: "64px" }}
        >
            <h1>{title}</h1>
            <p>This page is currently under development.</p>
            <Link to="/">Return to homepage</Link>
        </section>
    );
}

export default function App() {
    return (
        <BrowserRouter>
            <Routes>
                <Route element={<PublicLayout />}>

                    <Route index element={<HomePage />} />

                    <Route
                        path="/about"
                        element={<PlaceholderPage title="About Nyaya RAG" />}
                    />

                    <Route
                        path="/laws"
                        element={<PlaceholderPage title="Supported Laws" />}
                    />

                    <Route
                        path="/login"
                        element={<PlaceholderPage title="Login" />}
                    />

                    <Route
                        path="/register"
                        element={<PlaceholderPage title="Registration" />}
                    />

                    <Route
                        path="/disclaimer"
                        element={<PlaceholderPage title="Legal Disclaimer" />}
                    />

                    <Route
                        path="*"
                        element={<PlaceholderPage title="Page Not Found" />}
                    />

                </Route>
            </Routes>
        </BrowserRouter>
    );
}
