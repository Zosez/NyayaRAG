
import HeroSection from "../components/home/HeroSection";

import "./HomePage.css";

export default function HomePage() {
    return (
        <div className="home-page">

            <div
                className="home-background"
                aria-hidden="true"
            />

            <HeroSection />

        </div>
    );
}
