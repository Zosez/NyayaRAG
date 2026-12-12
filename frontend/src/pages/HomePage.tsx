
import HeroSection from "../components/home/HeroSection";
import "./HomePage.css";

export default function HomePage() {

    return (
        <div className="home-page">

            <div
                className="home-background"
                aria-hidden="true"
            >

                <img
                    className="home-statue"
                    src="/images/lady-justice.webp"
                    alt=""
                    fetchPriority="high"
                />

            </div>

            <HeroSection />

        </div>
    );
}
