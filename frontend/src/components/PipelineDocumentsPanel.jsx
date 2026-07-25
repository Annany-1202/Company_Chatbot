import React, { useCallback, useEffect, useState } from "react";
import { FiAlertTriangle, FiFileText, FiRefreshCw, FiTrash2 } from "react-icons/fi";
import {
  deletePipelineDocument,
  getOpenDocumentUrl,
  getPipelineDocuments,
} from "../services/documentService";

function formatBytes(bytes) {
  if (!bytes) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let index = 0;
  while (value >= 1024 && index < units.length - 1) {
    value /= 1024;
    index += 1;
  }
  return `${value.toFixed(1)} ${units[index]}`;
}

function PipelineDocumentsPanel() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [deletingPath, setDeletingPath] = useState("");

  const loadPipelineDocuments = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const res = await getPipelineDocuments();
      setDocuments(res.data || []);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load pipeline documents.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadPipelineDocuments();
  }, [loadPipelineDocuments]);

  const openDocument = (doc) => {
    if ((doc.source_folder || "").toLowerCase() === "website" && doc.filepath) {
      window.open(doc.filepath, "_blank", "noopener,noreferrer");
      return;
    }
    const url = getOpenDocumentUrl(doc.filename);
    window.open(url, "_blank", "noopener,noreferrer");
  };

  const removeDocument = async (doc) => {
    const confirmed = window.confirm(
      `Delete ${doc.filename}?\n\nThis will remove the file, delete embeddings, and free storage.`
    );
    if (!confirmed) return;

    setDeletingPath(doc.relative_path);
    setError("");
    try {
      await deletePipelineDocument({
        relative_path: doc.relative_path,
        filename: doc.filename,
        document_id: doc.id,
        source_folder: doc.source_folder,
        filepath: doc.filepath,
      });
      await loadPipelineDocuments();
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to delete document.");
    } finally {
      setDeletingPath("");
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-200">Pipeline Documents</h3>
        <button
          type="button"
          onClick={loadPipelineDocuments}
          className="flex items-center gap-2 px-3 py-1.5 text-xs rounded border border-gray-600 text-gray-300 hover:text-white hover:border-gray-500"
        >
          <FiRefreshCw size={12} /> Refresh
        </button>
      </div>

      <p className="text-xs text-gray-400">
        Lists local files and scraped website sources in the pipeline. Deleting removes embeddings and frees space.
      </p>

      {error && (
        <div className="flex items-center gap-2 bg-red-500/10 border border-red-500/30 text-red-400 px-3 py-2 rounded-lg text-sm">
          <FiAlertTriangle size={14} />
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-sm text-gray-400">Loading documents...</p>
      ) : documents.length === 0 ? (
        <p className="text-sm text-gray-500">No circulation documents found.</p>
      ) : (
        <div className="space-y-2 max-h-[30rem] overflow-y-auto pr-1">
          {documents.map((doc) => (
            <div
              key={doc.relative_path}
              className="flex items-center gap-3 bg-gray-800/50 border border-gray-700 rounded-lg px-3 py-2"
            >
              <FiFileText size={14} className="text-gray-400 flex-shrink-0" />

              <div className="flex-1 min-w-0">
                <button
                  type="button"
                  onClick={() => openDocument(doc)}
                  className="text-sm text-gray-200 hover:text-white truncate text-left w-full"
                  title="Open file"
                >
                  {doc.filename}
                </button>
                <p className="text-xs text-gray-500 truncate">
                  {doc.source_folder} · {doc.status} · {formatBytes(doc.size_bytes)} · {doc.chunk_count || 0} chunks
                </p>
              </div>

              <button
                type="button"
                onClick={() => removeDocument(doc)}
                disabled={deletingPath === doc.relative_path}
                className="flex items-center gap-1 px-2.5 py-1.5 text-xs rounded bg-red-600/20 hover:bg-red-600/30 text-red-300 disabled:opacity-60"
                title="Delete document from pipeline"
              >
                <FiTrash2 size={12} />
                {deletingPath === doc.relative_path ? "Deleting..." : "Delete"}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default PipelineDocumentsPanel;
