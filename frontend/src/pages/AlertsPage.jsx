import React, { useState, useEffect } from 'react';
import { AlertTriangle, ShieldAlert, Activity, RefreshCw } from 'lucide-react';

const AlertsPage = () => {
  const [alerts, setAlerts] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchAlerts = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
      const response = await fetch(`${backendUrl}/alerts?limit=50`, { cache: 'no-store' });
      
      if (!response.ok) throw new Error("Failed to fetch alerts data");
      
      const result = await response.json();
      
      // Formatting date and time
      const formattedAlerts = result.data.map(item => {
        const date = new Date(item.timestamp);
        return {
          ...item,
          timeLabel: date.toLocaleTimeString(),
          dateLabel: date.toLocaleDateString()
        };
      });
      
      setAlerts(formattedAlerts);
    } catch (err) {
      console.error(err);
      setError("Alerts fetch karne mein masla aa raha hai.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  return (
    <div className="max-w-7xl mx-auto animate-in fade-in duration-500">
      <div className="flex justify-between items-end mb-8">
        <div>
          <h2 className="text-3xl font-bold text-gray-800 tracking-tight flex items-center gap-2">
            <ShieldAlert className="w-8 h-8 text-red-500" />
            System Alerts
          </h2>
          <p className="text-gray-500 mt-1">Danger logs where CO₂ or Prediction exceeded 500 PPM</p>
        </div>
        <button 
          onClick={fetchAlerts}
          className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors shadow-sm"
        >
          <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin text-red-500' : ''}`} />
          Refresh Alerts
        </button>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 text-red-600 rounded-xl border border-red-100 flex items-center gap-2">
          <Activity className="w-5 h-5" />
          {error}
        </div>
      )}

      {/* Summary Banner */}
      <div className="bg-red-50 border border-red-100 rounded-2xl p-6 mb-8 flex items-start gap-4">
        <div className="p-3 bg-red-100 text-red-600 rounded-xl shrink-0">
          <AlertTriangle className="w-6 h-6" />
        </div>
        <div>
          <h3 className="text-red-800 font-bold text-lg">Danger Threshold Protocol</h3>
          <p className="text-red-600/80 mt-1 text-sm">
            This panel strictly logs instances where the hardware sensor or the AI model recorded carbon emission levels exceeding the safe threshold of <strong>500 PPM</strong>. These logs indicate critical pollution spikes that require immediate attention.
          </p>
        </div>
      </div>

      {/* Alerts Table */}
      <div className="bg-white rounded-2xl shadow-sm border border-red-100 overflow-hidden">
        <div className="p-6 border-b border-red-50 flex justify-between items-center bg-red-50/30">
          <h3 className="text-lg font-bold text-gray-800">Danger Logs</h3>
          <span className="text-sm font-medium px-3 py-1 bg-red-100 text-red-700 rounded-full">
            {alerts.length} Incidents Found
          </span>
        </div>
        
        <div className="overflow-auto max-h-[500px]">
          <table className="w-full text-left border-collapse">
            <thead className="sticky top-0 bg-white z-10 shadow-sm">
              <tr className="border-b border-gray-100 text-sm text-gray-500">
                <th className="p-4 font-medium">Incident Time</th>
                <th className="p-4 font-medium">Actual CO₂ (ppm)</th>
                <th className="p-4 font-medium">AI Prediction (ppm)</th>
                <th className="p-4 font-medium">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {isLoading ? (
                <tr><td colSpan="4" className="p-8 text-center text-gray-400">Scanning database for alerts...</td></tr>
              ) : alerts.length === 0 ? (
                <tr>
                  <td colSpan="4" className="p-12 text-center">
                    <div className="flex flex-col items-center justify-center">
                      <div className="w-16 h-16 bg-green-50 text-green-500 rounded-full flex items-center justify-center mb-4">
                        <ShieldAlert className="w-8 h-8" />
                      </div>
                      <h3 className="text-lg font-bold text-gray-800 mb-1">System is Safe</h3>
                      <p className="text-gray-500">No dangerous carbon emission spikes recorded yet.</p>
                    </div>
                  </td>
                </tr>
              ) : (
                alerts.map((row, idx) => {
                  const isActualDanger = row.co2 >= 500;
                  const isPredictionDanger = row.predicted_co2 >= 500;
                  
                  return (
                    <tr key={idx} className="hover:bg-red-50/20 transition-colors text-sm">
                      <td className="p-4 font-medium text-gray-700">
                        <div>{row.dateLabel}</div>
                        <div className="text-xs text-red-400 font-bold">{row.timeLabel}</div>
                      </td>
                      <td className="p-4">
                        <span className={`font-bold ${isActualDanger ? 'text-red-600' : 'text-gray-600'}`}>
                          {row.co2.toFixed(1)}
                        </span>
                      </td>
                      <td className="p-4">
                        {row.predicted_co2 ? (
                          <span className={`font-bold ${isPredictionDanger ? 'text-red-600' : 'text-gray-600'}`}>
                            {row.predicted_co2.toFixed(1)}
                          </span>
                        ) : (
                          <span className="text-gray-400">-</span>
                        )}
                      </td>
                      <td className="p-4">
                        <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-bold bg-red-100 text-red-700">
                          <AlertTriangle className="w-3 h-3" />
                          DANGER
                        </span>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default AlertsPage;
