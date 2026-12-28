import React from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/login");
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <div className="brand">
            <span className="brand-badge">TF</span>
            <span>TaskFlow AI</span>
          </div>
          <nav className="nav-links">
            <NavLink to="/" end className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              Dashboard
            </NavLink>
            <NavLink to="/tasks" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              My Tasks
            </NavLink>
            <NavLink to="/tasks/new" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              Create Task
            </NavLink>
            <NavLink to="/ai" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              AI Assistant
            </NavLink>
            <NavLink to="/settings" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              Profile / Settings
            </NavLink>
          </nav>
        </div>

        <div className="sidebar-footer">
          <div className="user-chip">
            <strong>{user?.full_name || "User"}</strong>
            <div>{user?.email}</div>
          </div>
          <button type="button" className="btn btn-secondary btn-sm" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </aside>

      <main className="main-content">{children}</main>
    </div>
  );
}
