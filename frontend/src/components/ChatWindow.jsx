import React, { useState, useRef, useEffect } from "react";
import { FiSend } from "react-icons/fi";
import MessageBubble from "./MessageBubble";

function ChatWindow({
  messages,
  onSendMessage,
  isLoading,
  conversationTitle,
}) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !isLoading) {
      onSendMessage(input.trim());
      setInput("");
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-gray-850">
      {/* Top bar */}
      <div className="px-6 py-3 border-b border-gray-700 bg-gray-900/50 backdrop-blur">
        <h2 className="text-white font-medium truncate">
          {conversationTitle || "New Conversation"}
        </h2>
      </div>

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-500">
            <div className="text-6xl mb-4">🤖</div>
            <h3 className="text-xl font-semibold text-gray-300 mb-2">
              Enterprise AI Assistant
            </h3>
            <p className="text-sm text-center max-w-md">
              Ask questions about company documents, compare product specifications,
              or retrieve technical diagrams and manuals.
            </p>
            {/* <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-lg w-full">
              {[
                "What are the torque specs for the AX-7500 axle?",
                "Compare BRK-9000 and EPS-4500 operating temperatures",
                "What lubricant is recommended for the GB-3200 gearbox?",
                "List all part numbers for the turbocharger TC-2200",
              ].map((example, i) => (
                <button
                  key={i}
                  onClick={() => {
                    setInput(example);
                  }}
                  className="text-left text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-4 py-3 rounded-lg border border-gray-700 transition-colors"
                >
                  {example}
                </button>
              ))}
            </div> */}
          </div>
        ) : (
          <>
            {messages.map((msg, idx) => (
              <MessageBubble key={msg.id || idx} message={msg} />
            ))}
            {isLoading && (
              <div className="flex justify-start mb-4">
                <div className="bg-gray-800 border border-gray-700 rounded-2xl px-5 py-3.5">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-green-400">AI Assistant</span>
                  </div>
                  <div className="flex items-center gap-1 mt-2">
                    <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }}></div>
                    <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }}></div>
                    <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }}></div>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="px-4 py-4 border-t border-gray-700 bg-gray-900/50">
        <form onSubmit={handleSubmit} className="flex gap-3 max-w-4xl mx-auto">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about company documents..."
            disabled={isLoading}
            className="flex-1 px-4 py-3 bg-gray-800 border border-gray-600 rounded-xl text-gray-100 placeholder-gray-500 focus:outline-none focus:border-blue-500 text-sm disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="px-4 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:text-gray-500 text-white rounded-xl transition-colors"
          >
            <FiSend size={18} />
          </button>
        </form>
      </div>
    </div>
  );
}

export default ChatWindow;
