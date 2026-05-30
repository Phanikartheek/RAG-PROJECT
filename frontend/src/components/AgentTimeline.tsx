import { CheckCircle2, CircleDotDashed } from "lucide-react";

import type { AgentOutput, WorkflowResponse } from "../types";

interface Props {
  outputs: AgentOutput[];
  metrics?: WorkflowResponse["metrics"];
}

export function AgentTimeline({ outputs, metrics }: Props) {
  return (
    <section className="workspace-panel">
      <div className="panel-heading">
        <div>
          <h2>Agent Monitor</h2>
          <p className="muted">{metrics ? `${metrics.agent_count} agents completed in ${metrics.elapsed_seconds}s` : "No run yet."}</p>
        </div>
        {metrics?.evaluation_score ? <span className="score-badge">{metrics.evaluation_score}%</span> : null}
      </div>
      <div className="agent-list">
        {outputs.length === 0 ? <p className="muted">Run a workflow to inspect agent output.</p> : null}
        {outputs.map((output, index) => (
          <article className="agent-row" key={`${output.role}-${index}`}>
            <div className="agent-icon">{output.content ? <CheckCircle2 size={20} /> : <CircleDotDashed size={20} />}</div>
            <div>
              <span className="agent-role">{output.role}</span>
              <h3>{output.title}</h3>
              <p>{output.content}</p>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
