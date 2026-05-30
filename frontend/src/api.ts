import type { AnalyticsSnapshot, DocumentRecord, StoredWorkflow, WorkflowResponse, WorkflowSummary } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "/api";

export async function runWorkflow(goal: string, model: string, topK: number): Promise<WorkflowResponse> {
  const response = await fetch(`${API_BASE}/workflows/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ goal, model: model || undefined, top_k: topK })
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function uploadDocument(file: File): Promise<Record<string, unknown>> {
  const body = new FormData();
  body.append("file", file);
  const response = await fetch(`${API_BASE}/documents/upload`, { method: "POST", body });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function listDocuments(): Promise<{ items: DocumentRecord[] }> {
  const response = await fetch(`${API_BASE}/documents`);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function loadAnalytics(): Promise<AnalyticsSnapshot> {
  const response = await fetch(`${API_BASE}/analytics`);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function searchMemory(query: string): Promise<{ items: Array<Record<string, unknown>> }> {
  const suffix = query ? `?query=${encodeURIComponent(query)}` : "";
  const response = await fetch(`${API_BASE}/memory${suffix}`);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function listWorkflows(): Promise<{ items: WorkflowSummary[] }> {
  const response = await fetch(`${API_BASE}/workflows`);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function getWorkflow(runId: string): Promise<StoredWorkflow> {
  const response = await fetch(`${API_BASE}/workflows/${encodeURIComponent(runId)}`);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}
