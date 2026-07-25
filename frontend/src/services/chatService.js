import api from "./api";

export const getConversations = () => api.get("/conversations");

export const createConversation = (title = "New Conversation") =>
  api.post("/conversations", { title });

export const deleteConversation = (id) => api.delete(`/conversations/${id}`);

export const getMessages = (conversationId) =>
  api.get(`/messages/${conversationId}`);

export const sendMessage = (conversationId, message) =>
  api.post("/chat", { conversation_id: conversationId, message });
