export interface Paper {
  id: string;
  title: string;
  authors: string[];
  abstract: string;
  doi: string | null;
  arxiv_id: string | null;
  year: number | null;
  journal: string;
  keywords: string[];
  status: "pending" | "processing" | "ready" | "failed";
  chunk_count: number;
  created_at: string;
  updated_at: string;
}

export interface PaperListResponse {
  items: Paper[];
  total: number;
  limit: number;
  offset: number;
}

export interface SourceChunk {
  paper_id: string;
  paper_title: string;
  chunk_index: number;
  page_number: number | null;
  text: string;
  score: number;
}

export interface RAGResponse {
  answer: string;
  sources: SourceChunk[];
  model: string;
  prompt_tokens: number;
  completion_tokens: number;
}

export interface APIKey {
  id: string;
  name: string;
  is_active: boolean;
  created_at: string;
  last_used_at: string | null;
}

export interface APIKeyCreated extends APIKey {
  key: string;
}
