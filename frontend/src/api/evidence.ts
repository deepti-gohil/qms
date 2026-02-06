import { http } from "./http";
import type { EvidenceFile, UUID } from "./types";

export async function uploadEvidence(file: File): Promise<EvidenceFile> {
  const form = new FormData();
  form.append("file", file);
  const r = await http.post("/evidence_files", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return r.data;
}

export async function getEvidence(id: UUID): Promise<EvidenceFile> {
  const r = await http.get(`/evidence_files/${id}`);
  return r.data;
}

export function downloadEvidenceUrl(id: UUID) {
  return `${http.defaults.baseURL}/evidence_files/${id}/download`;
}
