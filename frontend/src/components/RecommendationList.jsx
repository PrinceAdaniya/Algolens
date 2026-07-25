/*
 * RecommendationList.jsx
 * ----------------------
 * Shows the topics the backend recommends practising next.
 *
 * Receives `recommendations` (an array of topic objects) as a prop and
 * renders them as a simple ordered list. If the list is empty, it shows a
 * helpful empty-state message instead of a blank space.
 */

export default function RecommendationList({ recommendations }) {
  if (!recommendations || recommendations.length === 0) {
    return (
      <div className="panel">
        <h2 className="panel-title">Practise next</h2>
        <p className="empty">
          No recommendations yet. Log a few attempts to get started.
        </p>
      </div>
    );
  }

  return (
    <div className="panel">
      <h2 className="panel-title">Practise next</h2>
      <ol className="rec-list">
        {recommendations.map((topic) => (
          // React needs a unique "key" for each item in a list so it can
          // track them efficiently. topic_id is a natural unique value.
          <li key={topic.topic_id} className="rec-item">
            <span className="rec-name">{topic.topic_name}</span>
            <span className="rec-score">{topic.weakness_score.toFixed(2)}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}