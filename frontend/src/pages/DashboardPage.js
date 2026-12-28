import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import TaskCard from "../components/TaskCard";

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);

  async function loadStats() {
    setLoading(true);
    setError("");
    try {
      const data = await api.getDashboardStats();
      setStats(data);
    } catch (err) {
      setError(err.message || "Failed to load dashboard.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadStats();
  }, []);

  async function handleToggleComplete(id) {
    setBusyId(id);
    try {
      await api.completeTask(id);
      await loadStats();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  async function handleDelete(id) {
    setBusyId(id);
    try {
      await api.deleteTask(id);
      await loadStats();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p className="page-subtitle">Overview of your productivity and upcoming deadlines</p>
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <Link to="/ai" className="btn btn-secondary">AI Assistant</Link>
          <Link to="/tasks/new" className="btn btn-primary">+ New Task</Link>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {loading ? (
        <div className="card">Loading dashboard metrics...</div>
      ) : stats ? (
        <>
          <section className="stats-grid">
            <div className="stat-card">
              <div className="stat-label">Total Tasks</div>
              <div className="stat-value">{stats.total_tasks}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Completed</div>
              <div className="stat-value" style={{ color: "#16a34a" }}>{stats.completed_tasks}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Pending</div>
              <div className="stat-value" style={{ color: "#4f46e5" }}>{stats.pending_tasks}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Overdue</div>
              <div className="stat-value" style={{ color: "#dc2626" }}>{stats.overdue_tasks}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Due Today</div>
              <div className="stat-value" style={{ color: "#d97706" }}>{stats.due_today_tasks}</div>
            </div>
          </section>

          <div className="page-header">
            <h2 style={{ margin: 0, fontSize: "1.2rem" }}>Recent Tasks</h2>
            <Link to="/tasks" className="btn btn-secondary btn-sm">View All</Link>
          </div>

          {stats.recent_tasks.length === 0 ? (
            <div className="empty-state">
              <p>No tasks yet. Create your first task or ask the AI Assistant to break down a goal.</p>
              <Link to="/tasks/new" className="btn btn-primary">Create Task</Link>
            </div>
          ) : (
            <div className="task-grid">
              {stats.recent_tasks.map((task) => (
                <TaskCard
                  key={task.id}
                  task={task}
                  busyId={busyId}
                  onToggleComplete={handleToggleComplete}
                  onDelete={handleDelete}
                />
              ))}
            </div>
          )}
        </>
      ) : null}
    </div>
  );
}
