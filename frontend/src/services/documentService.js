import api from "./api";

export const uploadDocument = (file) => {
  const formData = new FormData();
  formData.append("file", file);
  return api.post("/upload_document", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const approveDocument = (documentId) =>
  api.post("/approve_document", { document_id: documentId });

export const getDocuments = () => api.get("/documents");

export const fetchWebsiteDocs = (url, maxPages = 10) =>
  api.post("/fetch_website_docs", { url, max_pages: maxPages });

export const generateEmbeddings = (filepath = null) =>
  api.post("/generate_embeddings", { filepath });

export const getAnalytics = () => api.get("/analytics");

export const getVectorStoreStats = () => api.get("/vector_store_stats");

export const getHealth = () => api.get("/health");

export const getPipelineDocuments = () => api.get("/pipeline_documents");

export const deletePipelineDocument = (payload) =>
  api.delete("/pipeline_documents", {
    data: payload,
  });

export const getOpenDocumentUrl = (documentName, pageNumber = null) => {
  const url = `http://localhost:8000/open_source_document?document_name=${encodeURIComponent(documentName)}`;
  if (pageNumber) {
    return `${url}#page=${pageNumber}`;
  }
  return url;
};
