/*
 * TopicCard.jsx
 * -------------
 * Displays a single topic's weakness score as a card with a coloured bar.
 *
 * "props" are the data passed INTO a component by its parent. Here the parent
 * passes one `topic` object: { topic_name, weakness_score, attempt_count }.
 */

// Turn a 0-1 weakness score into a colour: green (strong) -> red (weak).
function scoreColor(score) {
  if (score >= 0.66) return "#c0392b"; // weak  -> red
  if (score >= 0.33) return "#e08e0b"; // medium -> amber
  return "#2e8b57"; // strong -> green
}

export default function TopicCard({ topic }) {
  const percent = Math.round(topic.weakness_score * 100);
  const color = scoreColor(topic.weakness_score);

  return (
    <div className="card">
      <div className="card-head">
        <span className="topic-name">{topic.topic_name}</span>
        <span className="topic-score" style={{ color }}>
          {topic.weakness_score.toFixed(2)}
        </span>
      </div>

      {/* The bar visually fills according to the weakness score. */}
      <div className="bar-track">
        <div
          className="bar-fill"
          style={{ width: `${percent}%`, backgroundColor: color }}
        />
      </div>

      <div className="card-foot">
        {topic.attempt_count} attempt{topic.attempt_count === 1 ? "" : "s"}
      </div>
    </div>
  );
}