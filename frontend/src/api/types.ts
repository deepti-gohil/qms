export type UUID = string;

export type EvidenceFile = {
  id: UUID;
  filename: string;
  content_type: string | null;
  bytes: number | null;
  sha256: string | null;
  uploaded_at: string;
};

export type Sop = {
  id: UUID;
  title: string | null;
  code: string | null;
  version: string | null;
  effective_date: string | null;
  status: string | null;
  evidence_file_id?: UUID | null;
  uploaded_at?: string | null;
};

export type SopIngestion = {
  id: UUID;
  sop_id: UUID;
  evidence_file_id: UUID;
  bytes_sha256: string;
  created_at: string;
};

export type SopRevision = {
  id: UUID;
  sop_id: UUID;
  rev_code: string;
  status: string;
  effective_date: string | null;
  created_at: string;
  updated_at: string;
};

export type SopRevisionWithEvidence = {
  id: UUID;
  sop_id: UUID;
  rev_code: string;
  status: string;
  effective_date: string | null;
  created_at: string;
  updated_at: string;
  evidence_file_id: UUID;
  latest_ingestion_status: string;
  latest_ingestion_id: UUID;

};