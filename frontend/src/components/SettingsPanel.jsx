import React, { useState, useEffect, useCallback } from "react";
import { FiGlobe, FiCheck, FiX, FiRefreshCw, FiFileText, FiCheckCircle, FiDatabase } from "react-icons/fi";
import {
  fetchWebsiteDocs,
  getDocuments,
  approveDocument,
  generateEmbeddings,
  getVectorStoreStats,
} from "../services/documentService";

function SettingsPanel() {
  const [url, setUrl] = useState("");
  const [maxPages, setMaxPages] = useState(10);
  const [scraping, setScraping] = useState(false);
  const [scrapeResult, setScrapeResult] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [embedding, setEmbedding] = useState(false);
  const [embedResult, setEmbedResult] = useState(null);
  const [stats, setStats] = useState(null);

  const loadDocuments = useCallback(async () => {
    try {
      const res = await getDocuments();
      setDocuments(res.data);
    } catch {}
  }, []);

  const loadStats = useCallback(async () => {
    try {
      const res = await getVectorStoreStats();
      setStats(res.data);
    } catch {}
  }, []);

  useEffect(() => {
    loadDocuments();
    loadStats();
  }, [loadDocuments, loadStats]);

  const handleScrape = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;
    setScraping(true);
    setScrapeResult(null);
    try {
      const res = await fetchWebsiteDocs(url, maxPages);
      setScrapeResult({ success: true, message: res.data.message });
      loadDocuments();
      loadStats();
    } catch (err) {
      setScrapeResult({
        success: false,
        message: err.response?.data?.detail || "Scraping failed.",
      });
    } finally {
      setScraping(false);
    }
  };

  const handleApprove = async (docId) => {
    try {
      await approveDocument(docId);
      loadDocuments();
      loadStats();
    } catch {}
  };

  const handleReEmbed = async () => {
    setEmbedding(true);
    setEmbedResult(null);
    try {
      const res = await generateEmbeddings();
      setEmbedResult({ success: true, message: res.data.message });
      loadStats();
    } catch (err) {
      setEmbedResult({
        success: false,
        message: err.response?.data?.detail || "Embedding generation failed.",
      });
    } finally {
      setEmbedding(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Vector Store Stats */}
      {stats && (
        <div className="flex items-center gap-3 bg-gray-800/50 border border-gray-700 rounded-xl px-4 py-3">
          <FiDatabase className="text-blue-400" />
          <span className="text-sm text-gray-300">
            Vector Store: <strong className="text-white">{stats.total_chunks}</strong> chunks indexed
          </span>
        </div>
      )}

      {/* Website Scraping */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-gray-200 flex items-center gap-2">
          <FiGlobe size={16} /> Fetch Website Documentation
        </h3>
        <form onSubmit={handleScrape} className="flex gap-2">
          <input
            type="url"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://docs.example.com"
            className="flex-1 px-3 py-2 bg-gray-800 border border-gray-600 rounded-lg text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-blue-500"
          />
          <input
            type="number"
            min="1"
            max="50"
            value={maxPages}
            onChange={(e) => setMaxPages(parseInt(e.target.value) || 10)}
            className="w-20 px-3 py-2 bg-gray-800 border border-gray-600 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-blue-500"
            title="Max pages"
          />
          <button
            type="submit"
            disabled={scraping || !url.trim()}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 text-white rounded-lg text-sm transition-colors"
          >
            {scraping ? "Scraping..." : "Fetch"}
          </button>
        </form>
        {scrapeResult && (
          <div className={`flex items-center gap-2 text-sm px-3 py-2 rounded-lg ${
            scrapeResult.success ? "bg-green-500/10 text-green-400" : "bg-red-500/10 text-red-400"
          }`}>
            {scrapeResult.success ? <FiCheck /> : <FiX />}
            {scrapeResult.message}
          </div>
        )}
      </div>

      {/* Re-generate Embeddings */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-gray-200 flex items-center gap-2">
          <FiRefreshCw size={16} /> Re-generate Embeddings
        </h3>
        <p className="text-xs text-gray-400">
          Process all documents in the company_docs folder and update the vector store.
        </p>
        <button
          onClick={handleReEmbed}
          disabled={embedding}
          className="px-4 py-2 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-700 text-white rounded-lg text-sm transition-colors"
        >
          {embedding ? "Processing..." : "Generate Embeddings"}
        </button>
        {embedResult && (
          <div className={`flex items-center gap-2 text-sm px-3 py-2 rounded-lg ${
            embedResult.success ? "bg-green-500/10 text-green-400" : "bg-red-500/10 text-red-400"
          }`}>
            {embedResult.success ? <FiCheck /> : <FiX />}
            {embedResult.message}
          </div>
        )}
      </div>

      {/* Document List */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-gray-200 flex items-center gap-2">
          <FiFileText size={16} /> Documents ({documents.length})
        </h3>
        {documents.length === 0 ? (
          <p className="text-sm text-gray-500">No documents uploaded yet.</p>
        ) : (
          <div className="space-y-2 max-h-80 overflow-y-auto">
            {documents.map((doc) => (
              <div
                key={doc.id}
                className="flex items-center gap-3 bg-gray-800/50 border border-gray-700 rounded-lg px-3 py-2"
              >
                <FiFileText size={14} className="text-gray-400 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-gray-200 truncate">{doc.filename}</p>
                  <p className="text-xs text-gray-500">
                    {doc.source} · {doc.chunk_count} chunks ·{" "}
                    <span className={
                      doc.status === "ingested" ? "text-green-400" :
                      doc.status === "pending" ? "text-yellow-400" : "text-gray-400"
                    }>
                      {doc.status}
                    </span>
                  </p>
                </div>
                {doc.status === "pending" && (
                  <button
                    onClick={() => handleApprove(doc.id)}
                    className="flex items-center gap-1 px-2 py-1 bg-green-600/20 hover:bg-green-600/30 text-green-400 rounded text-xs transition-colors"
                  >
                    <FiCheckCircle size={12} /> Approve
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default SettingsPanel;
