import { Activity, Bot, Brain, Database, FileText, Gauge, History, MessageSquare, Settings } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { AgentTimeline } from "./components/AgentTimeline";
import { DocumentUpload } from "./components/DocumentUpload";
import { MetricGrid } from "./components/MetricGrid";
import { WorkspaceChat } from "./components/WorkspaceChat";
import { WorkflowHistory } from "./components/WorkflowHistory";
import { getWorkflow, listWorkflows, loadAnalytics, runWorkflow, searchMemory } from "./api";
import type { AnalyticsSnapshot, WorkflowResponse, WorkflowSummary } from "./types";

const navItems = [
  { id: "workspace", label: "Workspace", icon: MessageSquare },
  { id: "history", label: "History", icon: History },
  { id: "agents", label: "Agents", icon: Bot },
  { id: "documents", label: "Documents", icon: FileText },
  { id: "memory", label: "Memory", icon: Brain },
  { id: "analytics", label: "Analytics", icon: Gauge },
  { id: "settings", label: "Settings", icon: Settings }
] as const;

type ViewId = (typeof navItems)[number]["id"];

export default function App() {
  const [activeView, setActiveView] = useState<ViewId>("workspace");
  const [goal, setGoal] = useState("Build a Crop Recommendation System using Machine Learning");
  const [model, setModel] = useState("qwen3");
  const [topK, setTopK] = useState(4);
  const [response, setResponse] = useState<WorkflowResponse | null>(null);
  const [analytics, setAnalytics] = useState<AnalyticsSnapshot | null>(null);
  const [workflowHistory, setWorkflowHistory] = useState<WorkflowSummary[]>([]);
  const [memoryQuery, setMemoryQuery] = useState("");
  const [memoryItems, setMemoryItems] = useState<Array<Record<string, unknown>>>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadAnalytics().then(setAnalytics).catch(() => undefined);
    listWorkflows().then((data) => setWorkflowHistory(data.items)).catch(() => setWorkflowHistory([]));
  }, [response]);

  useEffect(() => {
    searchMemory(memoryQuery).then((data) => setMemoryItems(data.items)).catch(() => setMemoryItems([]));
  }, [memoryQuery, response]);

  const activeOutput = useMemo(() => response?.outputs ?? [], [response]);

  async function handleRun() {
    setIsRunning(true);
    setError(null);
    try {
      const result = await runWorkflow(goal, model, topK);
      setResponse(result);
      listWorkflows().then((data) => setWorkflowHistory(data.items)).catch(() => undefined);
      setActiveView("agents");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Workflow failed");
    } finally {
      setIsRunning(false);
    }
  }

  async function handleOpenWorkflow(runId: string) {
    setError(null);
    try {
      const stored = await getWorkflow(runId);
      setGoal(stored.goal);
      setResponse(stored);
      setActiveView("agents");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not open workflow run");
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar" aria-label="Primary navigation">
        <div className="brand-block">
          <div className="brand-mark"><Activity size={22} /></div>
          <div>
            <strong>Local Agents</strong>
            <span>Ollama workspace</span>
          </div>
        </div>
        <nav className="nav-list">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.id}
                className={activeView === item.id ? "nav-button active" : "nav-button"}
                onClick={() => setActiveView(item.id)}
                title={item.label}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </aside>

      <main className="main-surface">
        <header className="topbar">
          <div>
            <h1>Multi-Agent AI Collaboration</h1>
            <p>Local LLM workflow, document retrieval, memory, testing, and evaluation.</p>
          </div>
          <div className="status-pill">
            <Database size={16} />
            <span>{model}</span>
          </div>
        </header>

        {error ? <div className="error-banner">{error}</div> : null}

        {activeView === "workspace" ? (
          <WorkspaceChat
            goal={goal}
            model={model}
            topK={topK}
            isRunning={isRunning}
            onGoalChange={setGoal}
            onModelChange={setModel}
            onTopKChange={setTopK}
            onRun={handleRun}
            response={response}
          />
        ) : null}

        {activeView === "history" ? (
          <WorkflowHistory items={workflowHistory} onOpen={handleOpenWorkflow} />
        ) : null}

        {activeView === "agents" ? <AgentTimeline outputs={activeOutput} metrics={response?.metrics} /> : null}

        {activeView === "documents" ? <DocumentUpload /> : null}

        {activeView === "memory" ? (
          <section className="workspace-panel">
            <div className="panel-heading">
              <h2>Memory Explorer</h2>
              <input
                value={memoryQuery}
                onChange={(event) => setMemoryQuery(event.target.value)}
                placeholder="Search long-term memory"
              />
            </div>
            <div className="memory-list">
              {memoryItems.length === 0 ? <p className="muted">No memories match the current query.</p> : null}
              {memoryItems.map((item) => (
                <article className="memory-row" key={String(item.key)}>
                  <strong>{String(item.key).slice(0, 8)}</strong>
                  <p>{String(item.value)}</p>
                </article>
              ))}
            </div>
          </section>
        ) : null}

        {activeView === "analytics" ? <MetricGrid analytics={analytics} metrics={response?.metrics} /> : null}

        {activeView === "settings" ? (
          <section className="workspace-panel settings-grid">
            <div>
              <h2>Model Settings</h2>
              <p className="muted">Switch between local Ollama models without changing agent code.</p>
            </div>
            <label>
              Active model
              <select value={model} onChange={(event) => setModel(event.target.value)}>
                <option value="qwen3">Qwen 3</option>
                <option value="llama3">Llama 3</option>
                <option value="deepseek-r1">DeepSeek R1</option>
                <option value="mistral">Mistral</option>
              </select>
            </label>
            <label>
              Retrieval top K
              <input type="number" min={1} max={10} value={topK} onChange={(event) => setTopK(Number(event.target.value))} />
            </label>
          </section>
        ) : null}
      </main>
    </div>
  );
}
