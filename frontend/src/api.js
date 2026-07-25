/*
 * api.js
 * ------
 * One small place that knows how to talk to the backend. Every component
 * imports these functions instead of writing fetch() calls directly, so the
 * data-fetching logic lives in a single file (separation of concerns, the
 * same idea used in the backend's services layer).
 *
 * All URLs start with "/api", which Vite proxies to the FastAPI server
 * (see vite.config.js). So "/api/topics/weakness" reaches the backend's
 * "/topics/weakness" endpoint.
 */

// GET the weakness score for every topic, ranked weakest-first.
export async function fetchWeakness() {
  const res = await fetch("/api/topics/weakness");
  if (!res.ok) throw new Error("Could not load topic weakness");
  return res.json();
}

// GET today's recommended topics to practise.
export async function fetchRecommendations() {
  const res = await fetch("/api/recommendations/today");
  if (!res.ok) throw new Error("Could not load recommendations");
  return res.json();
}

// POST a new attempt. `attempt` is a plain object matching the backend's
// AttemptCreate schema (user_id, problem_id, time_taken_minutes, etc.).
export async function createAttempt(attempt) {
  const res = await fetch("/api/attempts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(attempt),
  });
  if (!res.ok) throw new Error("Could not save attempt");
  return res.json();
}