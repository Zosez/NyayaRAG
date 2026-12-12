
import { Outlet } from "react-router-dom";

import Navbar from "./Navbar";
import Footer from "./Footer";

import AuthVisual from "../auth/AuthVisual";

import "../auth/AuthLayout.css";

export default function AuthLayout() {

    return (
        <div className="auth-layout">

            <div className="auth-header">
                <Navbar />
            </div>

            <AuthVisual />

            <div className="auth-panel">

                <main className="auth-main">

                    <Outlet />

                </main>

                <Footer />

            </div>

        </div>
    );
}
