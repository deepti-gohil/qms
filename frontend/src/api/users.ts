import { http } from "./http";

export async function createUser(payload: { email: string; name?: string | null; role: string }) {
  const r = await http.post("/users", payload);
  return r.data;
}

export async function listUsers() {
  const r = await http.get("/users");
  return r.data;
}
