const request = require("supertest");

const API_URL = process.env.API_URL || "http://localhost:8000";

describe("TaskFlow AI Backend API Integration (Supertest)", () => {
  let token = "";
  let createdTaskId = "";
  const uniqueEmail = `supertest_${Date.now()}@example.com`;

  it("GET /health returns healthy status", async () => {
    const res = await request(API_URL).get("/health");
    expect(res.statusCode).toBe(200);
    expect(res.body.status).toBe("healthy");
  });

  it("POST /api/auth/register creates user and returns token", async () => {
    const res = await request(API_URL)
      .post("/api/auth/register")
      .send({
        email: uniqueEmail,
        password: "Password123!",
        full_name: "Supertest User",
      });
    expect(res.statusCode).toBe(201);
    expect(res.body.access_token).toBeTruthy();
    token = res.body.access_token;
  });

  it("POST /api/tasks creates a task for authenticated user", async () => {
    const res = await request(API_URL)
      .post("/api/tasks")
      .set("Authorization", `Bearer ${token}`)
      .send({
        title: "Supertest Task",
        description: "Verify CRUD via Supertest",
        priority: "High",
      });
    expect(res.statusCode).toBe(201);
    expect(res.body.title).toBe("Supertest Task");
    createdTaskId = res.body.id;
  });

  it("GET /api/tasks lists user tasks", async () => {
    const res = await request(API_URL)
      .get("/api/tasks")
      .set("Authorization", `Bearer ${token}`);
    expect(res.statusCode).toBe(200);
    expect(res.body.some((t) => t.id === createdTaskId)).toBe(true);
  });

  it("PUT /api/tasks/:id updates task", async () => {
    const res = await request(API_URL)
      .put(`/api/tasks/${createdTaskId}`)
      .set("Authorization", `Bearer ${token}`)
      .send({ priority: "Low" });
    expect(res.statusCode).toBe(200);
    expect(res.body.priority).toBe("Low");
  });

  it("DELETE /api/tasks/:id deletes task", async () => {
    const res = await request(API_URL)
      .delete(`/api/tasks/${createdTaskId}`)
      .set("Authorization", `Bearer ${token}`);
    expect(res.statusCode).toBe(200);
  });
});
