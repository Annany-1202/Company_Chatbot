import React, { useEffect } from "react";
import { FiX, FiChevronLeft, FiChevronRight } from "react-icons/fi";

function ImageLightbox({ images, currentIndex, onClose, onPrev, onNext }) {
  const hasMultiple = images.length > 1;

  useEffect(() => {
    const onKeyDown = (event) => {
      if (event.key === "Escape") {
        onClose();
      }
      if (hasMultiple && event.key === "ArrowLeft") {
        onPrev();
      }
      if (hasMultiple && event.key === "ArrowRight") {
        onNext();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [hasMultiple, onClose, onPrev, onNext]);

  if (!images.length || currentIndex < 0 || currentIndex >= images.length) {
    return null;
  }

  return (
    <div
      className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center px-4"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Image viewer"
    >
      <div
        className="relative w-full max-w-6xl h-[85vh] flex items-center justify-center"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          onClick={onClose}
          className="absolute top-3 right-3 z-10 bg-gray-900/80 hover:bg-gray-800 text-white rounded-full p-2 border border-gray-600"
          aria-label="Close image viewer"
          title="Close"
        >
          <FiX size={22} />
        </button>

        {hasMultiple && (
          <button
            onClick={onPrev}
            className="absolute left-3 z-10 bg-gray-900/80 hover:bg-gray-800 text-white rounded-full p-2 border border-gray-600"
            aria-label="Previous image"
            title="Previous"
          >
            <FiChevronLeft size={24} />
          </button>
        )}

        <img
          src={images[currentIndex].url}
          alt={images[currentIndex].alt}
          className="max-h-full max-w-full object-contain rounded-lg border border-gray-700"
        />

        {hasMultiple && (
          <button
            onClick={onNext}
            className="absolute right-3 z-10 bg-gray-900/80 hover:bg-gray-800 text-white rounded-full p-2 border border-gray-600"
            aria-label="Next image"
            title="Next"
          >
            <FiChevronRight size={24} />
          </button>
        )}

        <div className="absolute bottom-3 left-1/2 -translate-x-1/2 bg-gray-900/80 text-gray-200 text-xs px-3 py-1 rounded-full border border-gray-600">
          {currentIndex + 1} / {images.length}
        </div>
      </div>
    </div>
  );
}

export default ImageLightbox;
