import React, { useState } from "react";
import { api } from "../services/api";

export default function AIAssistantPage() {
  const [goal, setGoal] = useState("");
  const [context, setContext] = useState("");
  const [breakdown, setBreakdown] = useState(null);
  const [summaryData, setSummaryData] = useState(null);
  const [loadingBreakdown, setLoadingBreakdown] = useState(false);
  const [loadingSummary, setLoadingSummary] = useState(false);
  const [savingAll, setSavingAll] = useState(false);
  const [savedIndexes, setSavedIndexes] = useState({});
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function handleBreakdown(e) {
    e.preventDefault();
    setError("");
    setMessage("");
    setSavedIndexes({});
    setLoadingBreakdown(true);
    try {
      const res = await api.aiBreakdown({ goal, context });
      setBreakdown(res);
    } catch (err) {
      setError(err.message || "Failed to generate breakdown.");
    } finally {
      setLoadingBreakdown(false);
    }
  }

  async function handleSaveSubtask(subtask, index) {
    setError("");
    try {
      await api.createTask({
        title: subtask.title,
        description: subtask.description,
        priority: subtask.priority,
      });
      setSavedIndexes((prev) => ({ ...prev, [index]: true }));
      setMessage(`Saved "${subtask.title}" to your task list.`);
    } catch (err) {
      setError(err.message || "Failed to save subtask.");
    }
  }

  async function handleSaveAll() {
    if (!breakdown?.subtasks?.length) return;
    setSavingAll(true);
    setError("");
    try {
      const nextSaved = { ...savedIndexes };
      for (let i = 0; i < breakdown.subtasks.length; i += 1) {
        if (!nextSaved[i]) {
          const st = breakdown.subtasks[i];
          await api.createTask({
            title: st.title,
            description: st.description,
            priority: st.priority,
          });
          nextSaved[i] = true;
        }
      }
      setSavedIndexes(nextSaved);
      setMessage("All AI-generated subtasks have been saved to your task list.");
    } catch (err) {
      setError(err.message || "Failed to save all subtasks.");
    } finally {
      setSavingAll(false);
    }
  }

  async function handleSummarize() {
    setError("");
    setMessage("");
    setLoadingSummary(true);
    try {
      const res = await api.aiSummarize({ include_completed: false });
      setSummaryData(res);
    } catch (err) {
      setError(err.message || "Failed to summarize tasks.");
    } finally {
      setLoadingSummary(false);
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">AI Assistant</h1>
          <p className="page-subtitle">
            Break down large goals into actionable subtasks and summarize pending work
          </p>
        </div>
        <button type="button" className="btn btn-secondary" onClick={handleSummarize} disabled={loadingSummary}>
          {loadingSummary ? "Summarizing..." : "Summarize Pending Tasks"}
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {message && <div className="alert alert-success">{message}</div>}

      <div className="card">
        <h2 style={{ marginTop: 0, fontSize: "1.15rem" }}>Smart Task Breakdown</h2>
        <form onSubmit={handleBreakdown}>
          <div className="form-group">
            <label className="form-label" htmlFor="ai-goal">What do you want to accomplish?</label>
            <input
              id="ai-goal"
              type="text"
              className="form-control"
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
              placeholder="e.g., I need to prepare for my full-stack developer interview."
              required
              minLength={3}
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="ai-context">Additional Context (optional)</label>
            <textarea
              id="ai-context"
              className="form-control"
              rows={2}
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder="Timeline, focus areas, or constraints..."
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={loadingBreakdown}>
            {loadingBreakdown ? "Generating Plan..." : "Generate Subtasks & Plan"}
          </button>
        </form>
      </div>

      {breakdown && (
        <div className="card">
          <div className="page-header" style={{ marginBottom: 14 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Suggested Plan</h2>
              <span className="badge badge-demo">
                {breakdown.mode === "openai" ? "OpenAI API" : "Demo Mode"}
              </span>
            </div>
            <button
              type="button"
              className="btn btn-success btn-sm"
              onClick={handleSaveAll}
              disabled={savingAll}
            >
              {savingAll ? "Saving..." : "Save All to My Tasks"}
            </button>
          </div>

          <div className="alert alert-info">{breakdown.completion_plan}</div>

          <div className="task-grid">
            {breakdown.subtasks.map((st, idx) => (
              <div className="task-card" key={`${st.title}-${idx}`}>
                <div>
                  <div className="task-card-header">
                    <h3 className="task-title">{st.title}</h3>
                    <span className={`badge badge-${st.priority.toLowerCase()}`}>{st.priority}</span>
                  </div>
                  <p className="task-desc">{st.description}</p>
                </div>
                <div className="task-actions">
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    disabled={Boolean(savedIndexes[idx])}
                    onClick={() => handleSaveSubtask(st, idx)}
                  >
                    {savedIndexes[idx] ? "Saved" : "+ Save to Tasks"}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {summaryData && (
        <div className="card">
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 12 }}>
            <h2 style={{ margin: 0, fontSize: "1.15rem" }}>Pending Tasks Summary</h2>
            <span className="badge badge-demo">
              {summaryData.mode === "openai" ? "OpenAI API" : "Demo Mode"}
            </span>
          </div>
          <p>{summaryData.summary}</p>
          <h3 style={{ fontSize: "1rem", marginBottom: 8 }}>Priority Recommendations</h3>
          <ul style={{ margin: 0, paddingLeft: 20 }}>
            {summaryData.priority_recommendations.map((rec, i) => (
              <li key={i} style={{ marginBottom: 6 }}>{rec}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
