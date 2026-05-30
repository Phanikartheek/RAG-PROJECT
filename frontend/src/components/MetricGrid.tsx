import { Activity, Clock, Gauge, SearchCheck } from "lucide-react";

import type { AnalyticsSnapshot, WorkflowResponse } from "../types";

interface Props {
  analytics: AnalyticsSnapshot | null;
  metrics?: WorkflowResponse["metrics"];
}

export function MetricGrid({ analytics, metrics }: Props) {
  const items = [
    { label: "Workflow runs", value: analytics?.workflow_runs ?? 0, icon: Activity },
    { label: "Task completion", value: `${Math.round((analytics?.task_completion_rate ?? 0) * 100)}%`, icon: Gauge },
    { label: "Retrieved chunks", value: metrics?.retrieved_chunks ?? 0, icon: SearchCheck },
    { label: "Average time", value: `${analytics?.average_workflow_seconds ?? 0}s`, icon: Clock }
  ];

  return (
    <section className="workspace-panel">
      <div className="panel-heading">
        <h2>Analytics Dashboard</h2>
        <p className="muted">Operational signals for local workflow execution.</p>
      </div>
      <div className="metric-grid">
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <article className="metric-tile" key={item.label}>
              <Icon size={22} />
              <span>{item.label}</span>
              <strong>{item.value}</strong>
            </article>
          );
        })}
      </div>
    </section>
  );
}
