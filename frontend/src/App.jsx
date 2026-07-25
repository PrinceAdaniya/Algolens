/*
 * App.jsx
 * -------
 * The top-level component. It owns the shared data (weakness list and
 * recommendations), fetches it from the backend, and passes it down to the
 * child components. When an attempt is logged, it re-fetches so the screen
 * stays in sync.
 *
 * useState  -> remembers the data between renders.
 * useEffect -> runs code (here, the initial fetch) when the app first loads.
 */

import { useState, useEffect, useCallback } from "react";
import { fetchWeakness, fetchRecommendations } from "./api.js";
import TopicCard from "./components/TopicCard.jsx";
import RecommendationList from "./components/RecommendationList.jsx";
import AttemptForm from "./components/AttemptForm.jsx";

export default function App() {
  const [topics, setTopics] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [error, setError] = useState(null);

  // Load both datasets from the backend. Wrapped in useCallback so it has a
  // stable identity and can be safely reused by the form's onSaved handler.
  const loadData = useCallback(async () => {
    try {
      const [weakness, recs] = await Promise.all([
        fetchWeakness(),
        fetchRecommendations(),
      ]);
      setTopics(weakness);
      setRecommendations(recs);
      setError(null);
    } catch (err) {
      setError("Could not reach the backend. Start it with: uvicorn app.main:app --reload");
    }
  }, []);

  // Run loadData once, when the app first mounts.
  useEffect(() => {
    loadData();
  }, [loadData]);

  return (
    <div className="app">
      <header className="masthead">
        <div className="wordmark">
          Algo<span className="wordmark-accent">Lens</span>
        </div>
        <p className="tagline">A lens on where your practice is weakest.</p>
      </header>

      {error && <div className="banner banner-err">{error}</div>}

      <main className="layout">
        {/* Left column: the diagnostic readout. */}
        <section className="col col-main">
          <div className="section-label">
            <span className="section-index">01</span>
            <span>Weakness by topic</span>
          </div>

          {topics.length === 0 && !error ? (
            <p className="empty">
              No topics scored yet. Log an attempt to see your first reading.
            </p>
          ) : (
            <div className="card-grid">
              {topics.map((topic) => (
                <TopicCard key={topic.topic_id} topic={topic} />
              ))}
            </div>
          )}
        </section>

        {/* Right column: what to do about it. */}
        <aside className="col col-side">
          <div className="section-label">
            <span className="section-index">02</span>
            <span>Act on it</span>
          </div>

          <RecommendationList recommendations={recommendations} />
          <AttemptForm onSaved={loadData} />
        </aside>
      </main>

      <footer className="footer">
        AlgoLens · personal DSA learning analytics
      </footer>
    </div>
  );
}