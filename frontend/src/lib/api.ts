import type { APIKeyCreated, PaperListResponse, RAGResponse } from "@/types";

const BASE_URL = "/api/v1";

function getApiKey(): string {
  return localStorage.getItem("api_key") ?? "";
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const apiKey = getApiKey();
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(apiKey ? { Authorization: `Bearer ${apiKey}` } : {}),
      ...options.headers,
    },
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail ?? "Request failed");
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  papers: {
    list(limit = 20, offset = 0) {
      return request<PaperListResponse>(
        `/papers/?limit=${limit}&offset=${offset}`
      );
    },
    upload(formData: FormData) {
      return request<{ id: string }>("/papers/", {
        method: "POST",
        body: formData,
      });
    },
    delete(id: string) {
      return request<void>(`/papers/${id}`, { method: "DELETE" });
    },
  },

  rag: {
    query(payload: {
      question: string;
      top_k: number;
      score_threshold: number;
      paper_ids?: string[];
    }) {
      return request<RAGResponse>("/rag/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    },
  },

  keys: {
    list() {
      return request<APIKeyCreated[]>("/users/api-keys");
    },
    create(name: string) {
      return request<APIKeyCreated>("/users/api-keys", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name }),
      });
    },
    delete(id: string) {
      return request<void>(`/users/api-keys/${id}`, { method: "DELETE" });
    },
  },
};
