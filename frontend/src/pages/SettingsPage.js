import React, { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function SettingsPage() {
  const { user, logout } = useAuth();
  const [health, setHealth] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .health()
      .then(setHealth)
      .catch((err) => setError(err.message || "Could not reach backend health endpoint."));
  }, []);

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Profile & Settings</h1>
          <p className="page-subtitle">Account details and system connectivity</p>
        </div>
      </div>

      <div className="card" style={{ maxWidth: 640 }}>
        <h2 style={{ marginTop: 0, fontSize: "1.15rem" }}>User Profile</h2>
        <p><strong>Full Name:</strong> {user?.full_name}</p>
        <p><strong>Email:</strong> {user?.email}</p>
        <p><strong>User ID:</strong> <code>{user?.id}</code></p>
        <button type="button" className="btn btn-danger btn-sm" onClick={logout}>
          Sign Out
        </button>
      </div>

      <div className="card" style={{ maxWidth: 640 }}>
        <h2 style={{ marginTop: 0, fontSize: "1.15rem" }}>Backend & Integration Status</h2>
        {error && <div className="alert alert-error">{error}</div>}
        {health ? (
          <div>
            <p><strong>API Status:</strong> {health.status}</p>
            <p><strong>Database:</strong> {health.database} ({health.database_backend})</p>
            <p><strong>Authentication Mode:</strong> {health.auth_mode}</p>
            <p><strong>AI Assistant Mode:</strong> {health.ai_mode}</p>
          </div>
        ) : (
          !error && <p>Checking backend status...</p>
        )}
      </div>
    </div>
  );
}
