import { UploadCloud } from "lucide-react";
import { useEffect, useState } from "react";

import { listDocuments, uploadDocument } from "../api";
import type { DocumentRecord } from "../types";

export function DocumentUpload() {
  const [status, setStatus] = useState("Upload PDF, DOCX, TXT, or Markdown files for RAG.");
  const [isUploading, setIsUploading] = useState(false);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);

  useEffect(() => {
    refreshDocuments();
  }, []);

  function refreshDocuments() {
    listDocuments().then((data) => setDocuments(data.items)).catch(() => setDocuments([]));
  }

  async function handleFile(file: File | null) {
    if (!file) return;
    setIsUploading(true);
    setStatus(`Processing ${file.name}`);
    try {
      const result = await uploadDocument(file);
      setStatus(`Indexed ${String(result.chunks)} chunks from ${file.name}`);
      refreshDocuments();
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <section className="workspace-panel upload-panel">
      <label className="drop-zone">
        <UploadCloud size={34} />
        <strong>{isUploading ? "Indexing document" : "Add knowledge source"}</strong>
        <span>{status}</span>
        <input type="file" accept=".pdf,.docx,.txt,.md" onChange={(event) => handleFile(event.target.files?.[0] ?? null)} />
      </label>
      <div className="document-list">
        {documents.length === 0 ? <p className="muted">No indexed documents yet.</p> : null}
        {documents.map((document) => (
          <article className="document-row" key={document.id}>
            <strong>{document.filename}</strong>
            <span>{document.chunks} chunks · {new Date(document.created_at).toLocaleString()}</span>
          </article>
        ))}
      </div>
    </section>
  );
}
