import React, { useState } from "react";
import { FiChevronDown, FiChevronUp, FiFileText } from "react-icons/fi";

function SourceCitation({ source, index, onOpenSource }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-gray-700/50 rounded-lg px-3 py-2 text-xs">
      <div className="flex items-center gap-2 w-full text-left">
        <FiFileText size={12} className="text-blue-400 flex-shrink-0" />
        <button
          type="button"
          onClick={() => onOpenSource?.(source.document_name, source.page_number)}
          className="text-gray-300 flex-1 truncate hover:text-white text-left"
          title="Open source document"
        >
          [{index}] {source.document_name}
          {source.page_number ? ` — Page ${source.page_number}` : ""}
          {source.section_title ? ` — ${source.section_title}` : ""}
        </button>
        <span className="text-gray-500 flex-shrink-0">
          {(source.score * 100).toFixed(1)}%
        </span>
        <button
          type="button"
          onClick={() => setExpanded(!expanded)}
          className="text-gray-400 hover:text-white"
          aria-label={expanded ? "Collapse source snippet" : "Expand source snippet"}
          title={expanded ? "Collapse" : "Expand"}
        >
          {expanded ? (
            <FiChevronUp size={12} className="text-gray-400" />
          ) : (
            <FiChevronDown size={12} className="text-gray-400" />
          )}
        </button>
      </div>

      {expanded && (
        <div className="mt-2 pt-2 border-t border-gray-600">
          <p className="text-gray-400 leading-relaxed">{source.chunk_text}</p>
        </div>
      )}
    </div>
  );
}

export default SourceCitation;
