import React, { useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import SourceCitation from "./SourceCitation";
import ImageLightbox from "./ImageLightbox";
import UsedFilesModal from "./UsedFilesModal";
import { getOpenDocumentUrl } from "../services/documentService";

function MessageBubble({ message }) {
  const isUser = message.role === "user";
  const [lightboxIndex, setLightboxIndex] = useState(-1);
  const [showUsedFiles, setShowUsedFiles] = useState(false);

  let sources = [];
  let imagePaths = [];
  try {
    sources = typeof message.sources === "string" ? JSON.parse(message.sources) : message.sources || [];
  } catch {
    sources = [];
  }
  try {
    imagePaths = typeof message.image_paths === "string" ? JSON.parse(message.image_paths) : message.image_paths || [];
  } catch {
    imagePaths = [];
  }

  const images = useMemo(
    () => imagePaths.map((imgPath, idx) => {
      const filename = imgPath.split(/[\\/]/).pop();
      return {
        url: `http://localhost:8000/images/${filename}`,
        alt: `Retrieved ${idx + 1}`,
      };
    }),
    [imagePaths]
  );

  const showPrev = () => {
    if (!images.length) return;
    setLightboxIndex((prev) => (prev - 1 + images.length) % images.length);
  };

  const showNext = () => {
    if (!images.length) return;
    setLightboxIndex((prev) => (prev + 1) % images.length);
  };

  const usedFiles = useMemo(() => {
    const seen = new Set();
    return sources
      .filter((s) => s?.document_name)
      .filter((s) => {
        const ext = (s.document_name.split(".").pop() || "").toLowerCase();
        return ["pdf", "txt", "md", "html", "docx"].includes(ext);
      })
      .filter((s) => {
        if (seen.has(s.document_name)) return false;
        seen.add(s.document_name);
        return true;
      })
      .map((s) => ({
        document_name: s.document_name,
        page_number: s.page_number || null,
      }));
  }, [sources]);

  const openSourceDocument = (documentName, pageNumber = null) => {
    if (!documentName) return;
    const url = getOpenDocumentUrl(documentName, pageNumber);
    window.open(url, "_blank", "noopener,noreferrer");
  };

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-3xl rounded-2xl px-5 py-3.5 ${
          isUser
            ? "bg-blue-600 text-white"
            : "bg-gray-800 text-gray-100 border border-gray-700"
        }`}
      >
        {/* Avatar indicator */}
        <div className="flex items-center gap-2 mb-1.5">
          <span className={`text-xs font-semibold ${isUser ? "text-blue-200" : "text-green-400"}`}>
            {isUser ? "You" : "AI Assistant"}
          </span>
        </div>

        {/* Message content */}
        <div className="message-content text-sm leading-relaxed">
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </div>

        {/* Images */}
        {images.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2">
            {images.map((image, idx) => {
              return (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setLightboxIndex(idx)}
                  className="focus:outline-none"
                  aria-label={`Open image ${idx + 1}`}
                  title={`Open image ${idx + 1}`}
                >
                  <img
                    src={image.url}
                    alt={image.alt}
                    className="max-w-xs rounded-lg border border-gray-600 cursor-zoom-in hover:border-blue-400 transition-colors"
                  />
                </button>
              );
            })}
          </div>
        )}

        {/* Source citations */}
        {sources.length > 0 && (
          <div className="mt-3 pt-3 border-t border-gray-600">
            <div className="flex items-center justify-between mb-2">
              <p className="text-xs font-semibold text-gray-400">Sources:</p>
              {usedFiles.length > 0 && (
                <button
                  type="button"
                  onClick={() => setShowUsedFiles(true)}
                  className="text-xs text-gray-300 hover:text-white px-2 py-1 rounded border border-gray-600 hover:border-gray-500"
                >
                  View Used Files ({usedFiles.length})
                </button>
              )}
            </div>
            <div className="space-y-1.5">
              {sources.map((source, idx) => (
                <SourceCitation
                  key={idx}
                  source={source}
                  index={idx + 1}
                  onOpenSource={openSourceDocument}
                />
              ))}
            </div>
          </div>
        )}
      </div>

      {lightboxIndex >= 0 && (
        <ImageLightbox
          images={images}
          currentIndex={lightboxIndex}
          onClose={() => setLightboxIndex(-1)}
          onPrev={showPrev}
          onNext={showNext}
        />
      )}

      {showUsedFiles && (
        <UsedFilesModal
          files={usedFiles}
          onClose={() => setShowUsedFiles(false)}
          onOpenFile={(documentName, pageNumber) => openSourceDocument(documentName, pageNumber)}
        />
      )}
    </div>
  );
}

export default MessageBubble;
