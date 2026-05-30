import { Play, SlidersHorizontal } from "lucide-react";

import type { WorkflowResponse } from "../types";

interface Props {
  goal: string;
  model: string;
  topK: number;
  isRunning: boolean;
  response: WorkflowResponse | null;
  onGoalChange: (value: string) => void;
  onModelChange: (value: string) => void;
  onTopKChange: (value: number) => void;
  onRun: () => void;
}

export function WorkspaceChat(props: Props) {
  return (
    <section className="workspace-panel">
      <div className="compose-grid">
        <div className="goal-box">
          <label htmlFor="goal">User goal</label>
          <textarea
            id="goal"
            value={props.goal}
            onChange={(event) => props.onGoalChange(event.target.value)}
            rows={8}
          />
          <button className="primary-action" onClick={props.onRun} disabled={props.isRunning || !props.goal.trim()}>
            <Play size={18} />
            <span>{props.isRunning ? "Running workflow" : "Run agents"}</span>
          </button>
        </div>
        <div className="control-strip">
          <div className="control-title">
            <SlidersHorizontal size={18} />
            <strong>Run controls</strong>
          </div>
          <label>
            Model
            <select value={props.model} onChange={(event) => props.onModelChange(event.target.value)}>
              <option value="qwen3">Qwen 3</option>
              <option value="llama3">Llama 3</option>
              <option value="deepseek-r1">DeepSeek R1</option>
              <option value="mistral">Mistral</option>
            </select>
          </label>
          <label>
            Retrieval top K
            <input
              type="range"
              min={1}
              max={10}
              value={props.topK}
              onChange={(event) => props.onTopKChange(Number(event.target.value))}
            />
            <span>{props.topK} chunks</span>
          </label>
        </div>
      </div>

      {props.response ? (
        <div className="final-output">
          <h2>Final Delivery</h2>
          <pre>{props.response.final_response}</pre>
        </div>
      ) : (
        <div className="empty-state">
          <strong>Ready for a full agent run.</strong>
          <span>The manager will coordinate research, architecture, coding, testing, documentation, and evaluation.</span>
        </div>
      )}
    </section>
  );
}
