export type AgentRole =
  | "manager"
  | "research"
  | "architecture"
  | "coding"
  | "testing"
  | "documentation"
  | "evaluation";

export interface AgentOutput {
  role: AgentRole;
  title: string;
  content: string;
  score?: number | null;
  metadata: Record<string, unknown>;
}

export interface WorkflowResponse {
  goal: string;
  final_response: string;
  outputs: AgentOutput[];
  messages: unknown[];
  metrics: {
    project_id: string;
    agent_count: number;
    retrieved_chunks: number;
    elapsed_seconds: number;
    evaluation_score?: number | null;
  };
}

export interface WorkflowSummary {
  id: string;
  goal: string;
  model: string | null;
  top_k: number;
  evaluation_score: number | null;
  elapsed_seconds: number | null;
  retrieved_chunks: number | null;
  created_at: string;
}

export interface StoredWorkflow extends WorkflowResponse {
  created_at: string;
}

export interface DocumentRecord {
  id: number;
  filename: string;
  stored_as: string;
  chunks: number;
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface AnalyticsSnapshot {
  workflow_runs: number;
  agent_accuracy: number;
  task_completion_rate: number;
  retrieval_failures: number;
  agent_failures: number;
  average_workflow_seconds: number;
  last_run_at: string | null;
}
