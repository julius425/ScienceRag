import type { APIKeyCreated, PaperListResponse, RAGResponse } from "@/types";

const BASE_URL = "/api/v1";

export function getToken(): string {
  return localStorage.getItem("access_token") ?? "";
}

export function setToken(token: string): void {
  localStorage.setItem("access_token", token);
}

export function clearToken(): void {
  localStorage.removeItem("access_token");
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getToken();
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });

  if (res.status === 401) {
    clearToken();
    window.location.href = "/login";
    throw new Error("Unauthorized");
  }

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail ?? "Request failed");
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  auth: {
    async login(email: string, password: string): Promise<void> {
      const res = await fetch(`${BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(error.detail ?? "Login failed");
      }
      const data = await res.json();
      setToken(data.access_token);
    },
    logout(): void {
      clearToken();
      window.location.href = "/login";
    },
  },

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
