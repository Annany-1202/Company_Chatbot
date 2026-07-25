import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { FiArrowLeft, FiActivity, FiHeart, FiAlertCircle } from "react-icons/fi";
import UploadDocument from "../components/UploadDocument";
import SettingsPanel from "../components/SettingsPanel";
import AnalyticsDashboard from "../components/AnalyticsDashboard";
import PipelineDocumentsPanel from "../components/PipelineDocumentsPanel";
import { uploadDocument, getHealth } from "../services/documentService";
import { useTheme } from "../context/ThemeContext";

function SettingsPage() {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState("documents");
  const [health, setHealth] = useState(null);
  const { theme, setTheme } = useTheme();

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await getHealth();
        setHealth(res.data);
      } catch {
        setHealth({ status: "error", ollama: "disconnected" });
      }
    };
    checkHealth();
  }, []);

  const tabs = [
    { id: "documents", label: "Documents & Ingestion" },
    { id: "pipeline", label: "Pipeline Documents" },
    { id: "analytics", label: "Analytics" },
  ];

  return (
    <div className="flex h-screen bg-gray-900 text-gray-100">
      <div className="flex-1 flex flex-col max-w-4xl mx-auto w-full">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-700 flex items-center gap-4">
          <button
            onClick={() => navigate("/")}
            className="text-gray-400 hover:text-white transition-colors"
          >
            <FiArrowLeft size={20} />
          </button>
          <h1 className="text-lg font-bold text-white">Settings</h1>

          {/* Health Status */}
          <div className="ml-auto flex items-center gap-3">
            <div className="flex items-center rounded-lg border border-gray-600 p-1 gap-1">
              <button
                onClick={() => setTheme("light")}
                className={`px-2.5 py-1 text-xs rounded-md transition-colors ${
                  theme === "light"
                    ? "bg-gray-200 text-gray-900"
                    : "text-gray-400 hover:text-gray-200"
                }`}
              >
                Light
              </button>
              <button
                onClick={() => setTheme("dark")}
                className={`px-2.5 py-1 text-xs rounded-md transition-colors ${
                  theme === "dark"
                    ? "bg-gray-700 text-white"
                    : "text-gray-400 hover:text-gray-200"
                }`}
              >
                Dark
              </button>
            </div>

            {health && (
              <>
                <div className="flex items-center gap-1.5 text-xs">
                  <FiHeart
                    size={12}
                    className={health.status === "ok" ? "text-green-400" : "text-red-400"}
                  />
                  <span className="text-gray-400">API:</span>
                  <span className={health.status === "ok" ? "text-green-400" : "text-red-400"}>
                    {health.status === "ok" ? "Connected" : "Disconnected"}
                  </span>
                </div>
                <div className="flex items-center gap-1.5 text-xs">
                  <FiActivity
                    size={12}
                    className={health.ollama === "connected" ? "text-green-400" : "text-yellow-400"}
                  />
                  <span className="text-gray-400">Ollama:</span>
                  <span className={health.ollama === "connected" ? "text-green-400" : "text-yellow-400"}>
                    {health.ollama === "connected" ? "Connected" : "Disconnected"}
                  </span>
                </div>
              </>
            )}
          </div>
        </div>

        {/* Tabs */}
        <div className="px-6 pt-4 flex gap-1 border-b border-gray-700">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-4 py-2 text-sm rounded-t-lg transition-colors ${
                activeTab === tab.id
                  ? "bg-gray-800 text-white border-b-2 border-blue-500"
                  : "text-gray-400 hover:text-gray-200"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto px-6 py-6">
          {health && health.status !== "ok" && (
            <div className="flex items-center gap-2 bg-red-500/10 border border-red-500/30 text-red-400 px-4 py-3 rounded-xl mb-6 text-sm">
              <FiAlertCircle />
              Backend server is not reachable. Make sure it's running on http://localhost:8000
            </div>
          )}

          {activeTab === "documents" && (
            <div className="space-y-8">
              <UploadDocument onUpload={uploadDocument} />
              <SettingsPanel />
            </div>
          )}

          {activeTab === "pipeline" && <PipelineDocumentsPanel />}

          {activeTab === "analytics" && <AnalyticsDashboard />}
        </div>
      </div>
    </div>
  );
}

export default SettingsPage;
