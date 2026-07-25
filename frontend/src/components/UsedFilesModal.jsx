import React from "react";
import { FiX, FiFileText } from "react-icons/fi";

function UsedFilesModal({ files, onClose, onOpenFile }) {
  return (
    <div
      className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Used files"
    >
      <div
        className="w-full max-w-xl bg-gray-900 border border-gray-700 rounded-xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-4 py-3 border-b border-gray-700">
          <h3 className="text-sm font-semibold text-gray-100">Files Used In This Answer</h3>
          <button
            type="button"
            onClick={onClose}
            className="text-gray-400 hover:text-white"
            aria-label="Close"
            title="Close"
          >
            <FiX size={18} />
          </button>
        </div>

        <div className="max-h-80 overflow-y-auto p-3 space-y-2">
          {files.length === 0 ? (
            <p className="text-sm text-gray-400 px-1 py-2">No local source files were detected.</p>
          ) : (
            files.map((file, index) => (
              <button
                key={`${file.document_name}-${index}`}
                type="button"
                onClick={() => onOpenFile(file.document_name, file.page_number)}
                className="w-full flex items-center gap-3 px-3 py-2.5 bg-gray-800 hover:bg-gray-700 border border-gray-700 rounded-lg text-left"
              >
                <FiFileText className="text-gray-400 flex-shrink-0" size={14} />
                <div className="min-w-0 flex-1">
                  <p className="text-sm text-gray-100 truncate">{file.document_name}</p>
                  <p className="text-xs text-gray-400">
                    {file.page_number ? `Suggested page: ${file.page_number}` : "Open document"}
                  </p>
                </div>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default UsedFilesModal;
