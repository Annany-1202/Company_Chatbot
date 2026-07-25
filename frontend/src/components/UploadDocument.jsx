import React, { useState, useRef } from "react";
import { FiUpload, FiFile, FiCheck, FiX } from "react-icons/fi";

function UploadDocument({ onUpload }) {
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const fileRef = useRef(null);

  const ALLOWED = [".txt", ".pdf", ".docx", ".md", ".html"];

  const handleFile = async (file) => {
    const ext = "." + file.name.split(".").pop().toLowerCase();
    if (!ALLOWED.includes(ext)) {
      setResult({ success: false, message: `Unsupported file type: ${ext}` });
      return;
    }
    setUploading(true);
    setResult(null);
    try {
      await onUpload(file);
      setResult({ success: true, message: `"${file.name}" uploaded successfully. Pending approval.` });
    } catch (err) {
      setResult({
        success: false,
        message: err.response?.data?.detail || "Upload failed.",
      });
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files.length > 0) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-semibold text-gray-200">Upload Document</h3>
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => fileRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
          dragOver
            ? "border-blue-500 bg-blue-500/10"
            : "border-gray-600 hover:border-gray-500 bg-gray-800/50"
        }`}
      >
        <FiUpload className="mx-auto mb-2 text-gray-400" size={28} />
        <p className="text-sm text-gray-400">
          Drag & drop or click to upload
        </p>
        <p className="text-xs text-gray-500 mt-1">
          Supported: TXT, PDF, DOCX, MD, HTML
        </p>
        <input
          type="file"
          ref={fileRef}
          className="hidden"
          accept=".txt,.pdf,.docx,.md,.html"
          onChange={(e) => {
            if (e.target.files.length > 0) handleFile(e.target.files[0]);
          }}
        />
      </div>

      {uploading && (
        <div className="flex items-center gap-2 text-sm text-blue-400">
          <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin"></div>
          Uploading...
        </div>
      )}

      {result && (
        <div
          className={`flex items-center gap-2 text-sm px-3 py-2 rounded-lg ${
            result.success
              ? "bg-green-500/10 text-green-400"
              : "bg-red-500/10 text-red-400"
          }`}
        >
          {result.success ? <FiCheck /> : <FiX />}
          {result.message}
        </div>
      )}
    </div>
  );
}

export default UploadDocument;
