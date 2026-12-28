import React from "react";
import { Link } from "react-router-dom";

export default function TaskCard({ task, onToggleComplete, onDelete, busyId }) {
  const isCompleted = task.status === "Completed";
  const priorityClass = `badge badge-${task.priority.toLowerCase()}`;
  const statusClass = isCompleted ? "badge badge-completed" : "badge badge-pending";
  const isBusy = busyId === task.id;

  return (
    <article className={`task-card ${isCompleted ? "completed" : ""}`}>
      <div>
        <div className="task-card-header">
          <h3 className="task-title">{task.title}</h3>
          <span className={priorityClass}>{task.priority}</span>
        </div>
        {task.description && <p className="task-desc">{task.description}</p>}
      </div>

      <div>
        <div className="task-meta">
          <span className={statusClass}>{task.status}</span>
          {task.due_date && <span>Due: {task.due_date}</span>}
        </div>

        <div className="task-actions">
          <button
            type="button"
            className={`btn btn-sm ${isCompleted ? "btn-secondary" : "btn-success"}`}
            disabled={isBusy}
            onClick={() => onToggleComplete(task.id)}
          >
            {isCompleted ? "Reopen" : "Complete"}
          </button>
          <Link to={`/tasks/${task.id}/edit`} className="btn btn-secondary btn-sm">
            Edit
          </Link>
          <button
            type="button"
            className="btn btn-danger btn-sm"
            disabled={isBusy}
            onClick={() => onDelete(task.id)}
          >
            Delete
          </button>
        </div>
      </div>
    </article>
  );
}
