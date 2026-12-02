import { useEffect, useState } from "react";
import api from "./api/client";

function App() {
    const [status, setStatus] = useState("Connecting...");

    useEffect(() => {
        api.get("/health/")
            .then((response) => {
                setStatus(response.data.status);
            })
            .catch(() => {
                setStatus("Backend connection failed");
            });
    }, []);

    return (
        <main style={{
            padding: "60px",
            fontFamily: "Arial"
        }}>
            <h1>Nyaya RAG</h1>

            <p>
                Knowledge-Graph-Assisted Legal Intelligence
            </p>

            <p>Backend status: {status}</p>
        </main>
    );
}

export default App;