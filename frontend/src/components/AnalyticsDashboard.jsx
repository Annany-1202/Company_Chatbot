import React, { useState, useEffect, useCallback } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { getAnalytics } from "../services/documentService";
import { FiRefreshCw } from "react-icons/fi";

const COLORS = ["#3b82f6", "#8b5cf6", "#06b6d4", "#10b981", "#f59e0b", "#ef4444", "#ec4899", "#6366f1"];

function AnalyticsDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    try {
      const res = await getAnalytics();
      setData(res.data);
    } catch {
      setData(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  if (loading) {
    return (
      <div className="text-gray-400 text-sm text-center py-8">
        Loading analytics...
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-gray-500 text-sm text-center py-8">
        No analytics data available yet. Start by asking questions!
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-200">Query Analytics</h3>
        <button
          onClick={loadAnalytics}
          className="flex items-center gap-1 text-xs text-gray-400 hover:text-white transition-colors"
        >
          <FiRefreshCw size={12} /> Refresh
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 gap-3">
        <div className="bg-gray-800/50 border border-gray-700 rounded-xl p-4">
          <p className="text-xs text-gray-400">Total Queries</p>
          <p className="text-2xl font-bold text-white">{data.query_count}</p>
        </div>
        <div className="bg-gray-800/50 border border-gray-700 rounded-xl p-4">
          <p className="text-xs text-gray-400">Avg Response Time</p>
          <p className="text-2xl font-bold text-white">
            {data.average_response_time.toFixed(0)}
            <span className="text-sm font-normal text-gray-400"> ms</span>
          </p>
        </div>
      </div>

      {/* Top Queries Chart */}
      {data.top_queries.length > 0 && (
        <div className="space-y-2">
          <h4 className="text-xs font-semibold text-gray-400">Top Queries</h4>
          <div className="bg-gray-800/50 border border-gray-700 rounded-xl p-4" style={{ height: 250 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data.top_queries.slice(0, 6).map((q) => ({
                  name: q.query.length > 30 ? q.query.slice(0, 30) + "..." : q.query,
                  count: q.count,
                }))}
                layout="vertical"
                margin={{ top: 0, right: 20, left: 10, bottom: 0 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis type="number" tick={{ fill: "#9ca3af", fontSize: 12 }} />
                <YAxis type="category" dataKey="name" width={150} tick={{ fill: "#9ca3af", fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: "#1f2937", border: "1px solid #374151", borderRadius: 8, fontSize: 12 }}
                  labelStyle={{ color: "#e5e7eb" }}
                />
                <Bar dataKey="count" fill="#3b82f6" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Top Documents Pie Chart */}
      {data.top_documents.length > 0 && (
        <div className="space-y-2">
          <h4 className="text-xs font-semibold text-gray-400">Most Accessed Documents</h4>
          <div className="bg-gray-800/50 border border-gray-700 rounded-xl p-4" style={{ height: 250 }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.top_documents.map((d) => ({
                    name: d.document,
                    value: d.count,
                  }))}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  label={({ name, percent }) =>
                    `${name.length > 20 ? name.slice(0, 20) + "…" : name} (${(percent * 100).toFixed(0)}%)`
                  }
                  labelLine={{ stroke: "#6b7280" }}
                  dataKey="value"
                >
                  {data.top_documents.map((_, idx) => (
                    <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ backgroundColor: "#1f2937", border: "1px solid #374151", borderRadius: 8, fontSize: 12 }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}

export default AnalyticsDashboard;
