
import {
    BrowserRouter,
    Routes,
    Route,
    Link
} from "react-router-dom";


import DashboardLayout from "./components/layout/DashboardLayout";
import Profile from "./pages/Profile";
import Settings from "./pages/Settings";
import Help from "./pages/Help";
import Assistant from "./pages/Assistant";
import Dashboard from "./pages/Dashboard";

// Layouts
import PublicLayout from "./components/layout/PublicLayout";
import AuthLayout from "./components/layout/AuthLayout";


// Pages
import HomePage from "./pages/HomePage";
import RegisterPage from "./pages/RegisterPage";
import LoginPage from "./pages/LoginPage";


function PlaceholderPage({ title }: { title: string }) {
    return (
        <section
            className="container"
            style={{ paddingBlock: "64px" }}
        >

            <h1>{title}</h1>

            <p>
                This page is currently under development.
            </p>

            <Link to="/">
                Return to homepage
            </Link>

        </section>
    );
}


export default function App() {

    return (
        <BrowserRouter>

            <Routes>

                <Route path="/app" element={<DashboardLayout />}>
                    <Route path="profile" element={<Profile />} />
                    <Route path="settings" element={<Settings />} />
                    <Route path="help" element={<Help />} />
                    <Route path="assistant" element={<Assistant />} />
                    <Route path="dashboard" element={<Dashboard />} />
                    <Route path="*" element={<PlaceholderPage title="Coming soon" />} />
                </Route>

                {/* Public Pages */}

                <Route element={<PublicLayout />}>

                    <Route
                        index
                        element={<HomePage />}
                    />

                    <Route
                        path="/about"
                        element={
                            <PlaceholderPage title="About Nyaya RAG" />
                        }
                    />

                    <Route
                        path="/laws"
                        element={
                            <PlaceholderPage title="Supported Laws" />
                        }
                    />

                    <Route
                        path="/disclaimer"
                        element={
                            <PlaceholderPage title="Legal Disclaimer" />
                        }
                    />

                    <Route
                        path="*"
                        element={
                            <PlaceholderPage title="Page Not Found" />
                        }
                    />

                </Route>


                {/* Authentication Pages */}

                <Route element={<AuthLayout />}>

                    <Route
                        path="/register"
                        element={<RegisterPage />}
                    />

                    <Route
                        path="/login"
                        element={<LoginPage/>}
                    />

                    <Route
                        path="/forgot-password"
                        element={
                            <PlaceholderPage title="Reset Password" />
                        }
                    />
                    
                </Route>

    

            </Routes>

        </BrowserRouter>
    );
}
