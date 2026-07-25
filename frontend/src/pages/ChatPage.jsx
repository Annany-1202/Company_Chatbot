import React, { useState, useEffect, useCallback } from "react";
import ChatSidebar from "../components/ChatSidebar";
import ChatWindow from "../components/ChatWindow";
import {
  getConversations,
  createConversation,
  deleteConversation,
  getMessages,
  sendMessage,
} from "../services/chatService";

function ChatPage() {
  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationTitle, setConversationTitle] = useState("New Conversation");

  // Load conversations on mount
  const loadConversations = useCallback(async () => {
    try {
      const res = await getConversations();
      setConversations(res.data);
    } catch (err) {
      console.error("Failed to load conversations:", err);
    }
  }, []);

  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  // Load messages when conversation changes
  const loadMessages = useCallback(async (convId) => {
    if (!convId) return;
    try {
      const res = await getMessages(convId);
      setMessages(res.data);
    } catch (err) {
      console.error("Failed to load messages:", err);
    }
  }, []);

  useEffect(() => {
    if (activeConversationId) {
      loadMessages(activeConversationId);
      const conv = conversations.find((c) => c.id === activeConversationId);
      setConversationTitle(conv?.title || "New Conversation");
    } else {
      setMessages([]);
      setConversationTitle("New Conversation");
    }
  }, [activeConversationId, conversations, loadMessages]);

  const handleNewConversation = async () => {
    try {
      const res = await createConversation();
      await loadConversations();
      setActiveConversationId(res.data.id);
    } catch (err) {
      console.error("Failed to create conversation:", err);
    }
  };

  const handleDeleteConversation = async (id) => {
    try {
      await deleteConversation(id);
      if (activeConversationId === id) {
        setActiveConversationId(null);
      }
      await loadConversations();
    } catch (err) {
      console.error("Failed to delete conversation:", err);
    }
  };

  const handleSendMessage = async (text) => {
    // If no active conversation, create one first
    let convId = activeConversationId;
    if (!convId) {
      try {
        const res = await createConversation();
        convId = res.data.id;
        setActiveConversationId(convId);
      } catch (err) {
        console.error("Failed to create conversation:", err);
        return;
      }
    }

    // Optimistically add user message
    const tempUserMsg = {
      id: `temp-${Date.now()}`,
      conversation_id: convId,
      role: "user",
      content: text,
      sources: "[]",
      image_paths: "[]",
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    setIsLoading(true);

    try {
      const res = await sendMessage(convId, text);
      // Reload messages to get the real data (with sources, etc.)
      await loadMessages(convId);
      // Reload conversations to get updated title
      await loadConversations();
    } catch (err) {
      console.error("Failed to send message:", err);
      // Add error message
      setMessages((prev) => [
        ...prev,
        {
          id: `error-${Date.now()}`,
          conversation_id: convId,
          role: "assistant",
          content:
            "Sorry, I encountered an error processing your request. Please ensure the backend server and Ollama are running.",
          sources: "[]",
          image_paths: "[]",
          timestamp: new Date().toISOString(),
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-gray-900 text-gray-100">
      <ChatSidebar
        conversations={conversations}
        activeId={activeConversationId}
        onSelect={setActiveConversationId}
        onNew={handleNewConversation}
        onDelete={handleDeleteConversation}
      />
      <ChatWindow
        messages={messages}
        onSendMessage={handleSendMessage}
        isLoading={isLoading}
        conversationTitle={conversationTitle}
      />
    </div>
  );
}

export default ChatPage;
