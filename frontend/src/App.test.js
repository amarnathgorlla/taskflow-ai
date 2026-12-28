import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import "@testing-library/jest-dom";
import TaskCard from "./components/TaskCard";
import LoginPage from "./pages/LoginPage";
import { AuthProvider } from "./context/AuthContext";
import { MemoryRouter } from "react-router-dom";

test("renders TaskCard with priority, status, and actions", () => {
  const onToggleComplete = jest.fn();
  const onDelete = jest.fn();
  const task = {
    id: "task-1",
    title: "Review PostgreSQL indexes",
    description: "Check foreign keys and due_date index",
    priority: "High",
    status: "Pending",
    due_date: "2026-12-31",
  };

  render(
    <MemoryRouter>
      <TaskCard
        task={task}
        onToggleComplete={onToggleComplete}
        onDelete={onDelete}
        busyId={null}
      />
    </MemoryRouter>
  );

  expect(screen.getByText("Review PostgreSQL indexes")).toBeInTheDocument();
  expect(screen.getByText("High")).toBeInTheDocument();
  expect(screen.getByText("Pending")).toBeInTheDocument();

  fireEvent.click(screen.getByText("Complete"));
  expect(onToggleComplete).toHaveBeenCalledWith("task-1");

  fireEvent.click(screen.getByText("Delete"));
  expect(onDelete).toHaveBeenCalledWith("task-1");
});

test("renders LoginPage form fields", () => {
  render(
    <AuthProvider>
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    </AuthProvider>
  );

  expect(screen.getByText(/Sign in to TaskFlow AI/i)).toBeInTheDocument();
  expect(screen.getByLabelText(/Email/i)).toBeInTheDocument();
  expect(screen.getByLabelText(/Password/i)).toBeInTheDocument();
});
