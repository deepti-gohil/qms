import { http } from "./http";
import type { Sop, SopIngestion, UUID, SopRevision, SopRevisionWithEvidence } from "./types";

export async function uploadSop(params: {
  file: File;
  title?: string | null;
  code?: string | null;
  version?: string | null;
  effective_date?: string | null; // YYYY-MM-DD
  status?: string; // default "draft"
}): Promise<Sop> {
  const form = new FormData();
  form.append("file", params.file);
  if (params.title != null) form.append("title", params.title);
  if (params.code != null) form.append("code", params.code);
  if (params.version != null) form.append("version", params.version);
  if (params.effective_date != null) form.append("effective_date", params.effective_date);
  if (params.status != null) form.append("status", params.status);

  const r = await http.post("/sops/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return r.data;
}

export async function listSops(limit = 100, offset = 0): Promise<Sop[]> {
  const r = await http.get("/sops", { params: { limit, offset } });
  return r.data;
}

export async function listSopRevisions(sopId: UUID, limit = 100, offset = 0): Promise<SopRevisionWithEvidence[]> {
  const r = await http.get(`/sops/${sopId}/revisions`, { params: { limit, offset } });
  return r.data;
}

export async function getSop(id: UUID): Promise<Sop> {
  const r = await http.get(`/sops/${id}`);
  return r.data;
}

export function downloadSopUrl(id: UUID) {
  return `${http.defaults.baseURL}/sops/${id}/download`;
}

export async function ingestSop(id: UUID): Promise<SopIngestion> {
  const r = await http.post(`/sops/${id}/ingest`);
  return r.data;
}

export async function listSopIngestions(id: UUID): Promise<SopIngestion[]> {
  const r = await http.get(`/sops/${id}/ingestions`);
  return r.data;
}

export async function listSopSteps(id: UUID) {
  const r = await http.get(`/sops/${id}/steps`);
  return r.data;
}

export async function listSopRules(id: UUID) {
  const r = await http.get(`/sops/${id}/rules`);
  return r.data;
}

export async function updateSopRevision(sopId: UUID, params: {
  file: File;
  title?: string | null;
  code?: string | null;
  version?: string | null;
  effective_date?: string | null; // YYYY-MM-DD
  status?: string; // default "draft"
  notes?: string; // default "draft"
}): Promise<Sop> {
  const form = new FormData();
  form.append("file", params.file);
  if (params.title != null) form.append("title", params.title);
  if (params.code != null) form.append("code", params.code);
  if (params.version != null) form.append("version", params.version);
  if (params.effective_date != null) form.append("effective_date", params.effective_date);
  if (params.status != null) form.append("status", params.status);
  if (params.notes != null) form.append("status", params.notes);

  const r = await http.post(`/sops/replace-file/${sopId}`, form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return r.data;
}

