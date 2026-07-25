/*
 * AttemptForm.jsx
 * ---------------
 * A form for logging a new problem-solving attempt. On submit it POSTs to the
 * backend via createAttempt(), then tells the parent to refresh the data.
 *
 * "state" is data a component remembers and can change over time. useState
 * gives us one piece of state per field, plus a status message.
 */

import { useState } from "react";
import { createAttempt } from "../api.js";

// The fields we collect, with sensible starting values.
const EMPTY = {
  user_id: 1,
  problem_id: 1,
  time_taken_minutes: 20,
  attempts_count: 1,
  hints_used: 0,
  solved_independently: true,
  confidence: 3,
};

export default function AttemptForm({ onSaved }) {
  const [form, setForm] = useState(EMPTY);
  const [status, setStatus] = useState(null); // null | "saving" | "saved" | "error"

  // Update one field. Numbers stay numbers; the checkbox stays a boolean.
  function update(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit() {
    setStatus("saving");
    try {
      await createAttempt(form);
      setStatus("saved");
      onSaved(); // ask the parent to reload weakness + recommendations
    } catch (err) {
      setStatus("error");
    }
  }

  return (
    <div className="panel">
      <h2 className="panel-title">Log an attempt</h2>

      <div className="form-grid">
        <label className="field">
          <span>Problem ID</span>
          <input
            type="number"
            value={form.problem_id}
            onChange={(e) => update("problem_id", Number(e.target.value))}
          />
        </label>

        <label className="field">
          <span>Time (minutes)</span>
          <input
            type="number"
            value={form.time_taken_minutes}
            onChange={(e) => update("time_taken_minutes", Number(e.target.value))}
          />
        </label>

        <label className="field">
          <span>Attempts</span>
          <input
            type="number"
            value={form.attempts_count}
            onChange={(e) => update("attempts_count", Number(e.target.value))}
          />
        </label>

        <label className="field">
          <span>Hints used</span>
          <input
            type="number"
            value={form.hints_used}
            onChange={(e) => update("hints_used", Number(e.target.value))}
          />
        </label>

        <label className="field">
          <span>Confidence (1–5)</span>
          <input
            type="number"
            min="1"
            max="5"
            value={form.confidence}
            onChange={(e) => update("confidence", Number(e.target.value))}
          />
        </label>

        <label className="field field-check">
          <span>Solved independently</span>
          <input
            type="checkbox"
            checked={form.solved_independently}
            onChange={(e) => update("solved_independently", e.target.checked)}
          />
        </label>
      </div>

      <button className="submit" onClick={handleSubmit} disabled={status === "saving"}>
        {status === "saving" ? "Saving…" : "Save attempt"}
      </button>

      {/* Feedback line: reports what happened in the interface's own voice. */}
      {status === "saved" && <p className="msg msg-ok">Attempt saved.</p>}
      {status === "error" && (
        <p className="msg msg-err">Could not save. Is the backend running?</p>
      )}
    </div>
  );
}