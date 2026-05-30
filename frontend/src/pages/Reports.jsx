import React, { useState, useEffect } from 'react';
import { Download, RefreshCw, Database, Activity } from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const Reports = () => {
  const [historyData, setHistoryData] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchHistory = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
      const response = await fetch(`${backendUrl}/history?limit=50`);
      
      if (!response.ok) throw new Error("Failed to fetch historical data");
      
      const result = await response.json();
      
      // Data ko format kar rahe hain chart aur table ke liye
      const formattedData = result.data.map(item => {
        const date = new Date(item.timestamp);
        return {
          ...item,
          // Extract time in HH:MM:SS format
          timeLabel: date.toLocaleTimeString(),
          dateLabel: date.toLocaleDateString()
        };
      }).reverse(); // Reverse ta-kay oldest pehle aaye chart ke liye (left to right)
      
      setHistoryData(formattedData);
    } catch (err) {
      console.error(err);
      setError("Database se connect nahi ho saka.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  // CSV format mein download karne ka function
  const downloadCSV = () => {
    if (historyData.length === 0) return;
    
    // CSV Header
    let csvContent = "data:text/csv;charset=utf-8,";
    csvContent += "Date,Time,CO2 (ppm),Temperature (C),Humidity (%),AI Predicted CO2\n";
    
    // Rows
    historyData.forEach(row => {
      csvContent += `${row.dateLabel},${row.timeLabel},${row.co2},${row.temperature},${row.humidity},${row.predicted_co2 || 'N/A'}\n`;
    });
    
    // Download trigger
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "carbon_emission_report.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="max-w-7xl mx-auto animate-in fade-in duration-500">
      <div className="flex justify-between items-end mb-8">
        <div>
          <h2 className="text-3xl font-bold text-gray-800 tracking-tight flex items-center gap-2">
            <Database className="w-8 h-8 text-indigo-500" />
            Historical Reports
          </h2>
          <p className="text-gray-500 mt-1">View historical records from the MongoDB database</p>
        </div>
        <div className="flex gap-3">
          <button 
            onClick={fetchHistory}
            className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors shadow-sm"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin text-indigo-500' : ''}`} />
            Refresh
          </button>
          <button 
            onClick={downloadCSV}
            disabled={historyData.length === 0}
            className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:bg-indigo-400 transition-colors shadow-md shadow-indigo-500/20"
          >
            <Download className="w-4 h-4" />
            Export CSV
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 text-red-600 rounded-xl border border-red-100 flex items-center gap-2">
          <Activity className="w-5 h-5" />
          {error}
        </div>
      )}

      {/* Historical Chart */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 mb-8">
        <h3 className="text-lg font-bold text-gray-800 mb-6">CO₂ Emission Trends (Last 50 Readings)</h3>
        {isLoading ? (
          <div className="h-64 flex items-center justify-center text-gray-400">Loading chart data...</div>
        ) : historyData.length > 0 ? (
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={historyData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorCo2Hist" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f3f4f6" />
                <XAxis dataKey="timeLabel" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#9ca3af' }} />
                <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#9ca3af' }} />
                <Tooltip 
                  contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                />
                <Area type="monotone" dataKey="co2" name="Actual CO2" stroke="#6366f1" strokeWidth={3} fillOpacity={1} fill="url(#colorCo2Hist)" />
                <Area type="monotone" dataKey="predicted_co2" name="AI Prediction" stroke="#14b8a6" strokeWidth={2} strokeDasharray="5 5" fill="none" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="h-64 flex items-center justify-center text-gray-400">No data available in the database yet.</div>
        )}
      </div>

      {/* Data Table */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="p-6 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
          <h3 className="text-lg font-bold text-gray-800">Detailed Database Logs</h3>
          <span className="text-sm font-medium px-3 py-1 bg-indigo-100 text-indigo-700 rounded-full">
            Showing latest records
          </span>
        </div>
        
        <div className="overflow-auto max-h-[400px]">
          <table className="w-full text-left border-collapse">
            <thead className="sticky top-0 bg-gray-50 z-10">
              <tr className="border-b border-gray-100 text-sm text-gray-500">
                <th className="p-4 font-medium">Date & Time</th>
                <th className="p-4 font-medium">Actual CO₂ (ppm)</th>
                <th className="p-4 font-medium">Temperature (°C)</th>
                <th className="p-4 font-medium">Humidity (%)</th>
                <th className="p-4 font-medium">AI Prediction (ppm)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {isLoading ? (
                <tr><td colSpan="5" className="p-8 text-center text-gray-400">Fetching logs...</td></tr>
              ) : historyData.length === 0 ? (
                <tr><td colSpan="5" className="p-8 text-center text-gray-400">No logs found in MongoDB.</td></tr>
              ) : (
                // Displaying in descending order (latest first)
                [...historyData].reverse().map((row, idx) => (
                  <tr key={idx} className="hover:bg-gray-50/50 transition-colors text-sm">
                    <td className="p-4 font-medium text-gray-700">
                      <div>{row.dateLabel}</div>
                      <div className="text-xs text-gray-400 font-normal">{row.timeLabel}</div>
                    </td>
                    <td className="p-4 text-gray-700">{row.co2.toFixed(1)}</td>
                    <td className="p-4 text-gray-500">{row.temperature.toFixed(1)}</td>
                    <td className="p-4 text-gray-500">{row.humidity.toFixed(1)}</td>
                    <td className="p-4">
                      {row.predicted_co2 ? (
                        <span className="text-teal-600 font-medium">{row.predicted_co2.toFixed(1)}</span>
                      ) : (
                        <span className="text-gray-400">-</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Reports;
