import { Clock, FolderOpen, RotateCcw } from "lucide-react";

import type { WorkflowSummary } from "../types";

interface Props {
  items: WorkflowSummary[];
  onOpen: (runId: string) => void;
}

export function WorkflowHistory({ items, onOpen }: Props) {
  return (
    <section className="workspace-panel">
      <div className="panel-heading">
        <div>
          <h2>Workflow History</h2>
          <p className="muted">Saved agent runs stay available after backend restarts.</p>
        </div>
      </div>
      <div className="history-list">
        {items.length === 0 ? <p className="muted">No saved workflow runs yet.</p> : null}
        {items.map((item) => (
          <article className="history-row" key={item.id}>
            <div className="history-main">
              <FolderOpen size={20} />
              <div>
                <h3>{item.goal}</h3>
                <span>
                  {item.model || "default model"} · {item.elapsed_seconds ?? 0}s · {item.retrieved_chunks ?? 0} chunks
                </span>
              </div>
            </div>
            <div className="history-meta">
              <span className="time-label">
                <Clock size={15} />
                {new Date(item.created_at).toLocaleString()}
              </span>
              {item.evaluation_score !== null ? <span className="score-badge">{item.evaluation_score}%</span> : null}
              <button className="icon-action" onClick={() => onOpen(item.id)} title="Open workflow run">
                <RotateCcw size={18} />
              </button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
