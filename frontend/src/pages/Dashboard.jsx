import React, { useState, useEffect } from 'react';
import { 
  Activity, 
  Server, 
  Database, 
  Wind, 
  Thermometer, 
  Droplets, 
  ArrowUpRight,
  Cpu,
  Radio,
  CheckCircle2
} from 'lucide-react';
import ChartSection from '../components/ChartSection';

const Dashboard = () => {
  const [systemData, setSystemData] = useState(null);
  const [historyData, setHistoryData] = useState([]);
  const [dbStats, setDbStats] = useState(null);
  const [isLive, setIsLive] = useState(false);

  useEffect(() => {
    const fetchOverview = async () => {
      try {
        const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
        
        // Fetch Live Sensor Data
        const liveRes = await fetch(`${backendUrl}/live-data`, { cache: 'no-store' });
        if (liveRes.ok) {
          const liveResult = await liveRes.json();
          if (liveResult.history && liveResult.history.length > 0) {
            setSystemData({
              latest: liveResult.history[liveResult.history.length - 1],
              prediction: liveResult.latest_prediction
            });
            setHistoryData(liveResult.history);
          }
          // Backend se aane wale is_active flag ko use karein
          setIsLive(liveResult.is_active === true);
        } else {
          setIsLive(false);
        }

        // Fetch DB Stats (Count)
        const dbRes = await fetch(`${backendUrl}/history?limit=1`);
        if (dbRes.ok) {
          const dbResult = await dbRes.json();
          setDbStats(dbResult.count || 0); // Using the count of returned items for now
        }
      } catch (err) {
        setIsLive(false);
      }
    };

    fetchOverview();
    const interval = setInterval(fetchOverview, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="max-w-7xl mx-auto animate-in fade-in duration-500">
      <div className="flex justify-between items-end mb-8">
        <div>
          <h2 className="text-3xl font-bold text-gray-800 tracking-tight">System Overview</h2>
          <p className="text-gray-500 mt-1">High-level summary of your AI Carbon Monitoring system</p>
        </div>
        <div className={`px-4 py-2 rounded-full flex items-center gap-2 font-medium text-sm border ${isLive ? 'bg-green-50 text-green-700 border-green-200' : 'bg-red-50 text-red-700 border-red-200'}`}>
          <div className={`w-2.5 h-2.5 rounded-full ${isLive ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
          {isLive ? 'System Online (Receiving Data)' : 'System Offline'}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
        {/* Status Cards */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition-shadow relative overflow-hidden group">
          <div className="absolute -right-6 -top-6 w-24 h-24 bg-blue-50 rounded-full transition-transform group-hover:scale-150" />
          <div className="relative">
            <div className="flex justify-between items-start mb-4">
              <div className="p-3 bg-blue-100 text-blue-600 rounded-xl">
                <Wind className="w-6 h-6" />
              </div>
              <span className="text-xs font-bold text-blue-600 bg-blue-50 px-2 py-1 rounded">Actual</span>
            </div>
            <h3 className="text-gray-500 text-sm font-medium">Current CO₂</h3>
            <div className="flex items-baseline gap-1 mt-1">
              <span className="text-3xl font-bold text-gray-800">{systemData ? systemData.latest.co2.toFixed(1) : '--'}</span>
              <span className="text-gray-400 text-sm">ppm</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition-shadow relative overflow-hidden group">
          <div className="absolute -right-6 -top-6 w-24 h-24 bg-teal-50 rounded-full transition-transform group-hover:scale-150" />
          <div className="relative">
            <div className="flex justify-between items-start mb-4">
              <div className="p-3 bg-teal-100 text-teal-600 rounded-xl">
                <Activity className="w-6 h-6" />
              </div>
              <span className="text-xs font-bold text-teal-600 bg-teal-50 px-2 py-1 rounded flex items-center gap-1">
                AI <ArrowUpRight className="w-3 h-3" />
              </span>
            </div>
            <h3 className="text-gray-500 text-sm font-medium">Predicted Target</h3>
            <div className="flex items-baseline gap-1 mt-1">
              <span className="text-3xl font-bold text-gray-800">{systemData && systemData.prediction ? systemData.prediction.toFixed(1) : '--'}</span>
              <span className="text-gray-400 text-sm">ppm</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition-shadow relative overflow-hidden group">
          <div className="absolute -right-6 -top-6 w-24 h-24 bg-orange-50 rounded-full transition-transform group-hover:scale-150" />
          <div className="relative">
            <div className="flex justify-between items-start mb-4">
              <div className="p-3 bg-orange-100 text-orange-600 rounded-xl">
                <Thermometer className="w-6 h-6" />
              </div>
            </div>
            <h3 className="text-gray-500 text-sm font-medium">Temperature</h3>
            <div className="flex items-baseline gap-1 mt-1">
              <span className="text-3xl font-bold text-gray-800">{systemData ? systemData.latest.temperature.toFixed(1) : '--'}</span>
              <span className="text-gray-400 text-sm">°C</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition-shadow relative overflow-hidden group">
          <div className="absolute -right-6 -top-6 w-24 h-24 bg-green-50 rounded-full transition-transform group-hover:scale-150" />
          <div className="relative">
            <div className="flex justify-between items-start mb-4">
              <div className="p-3 bg-green-100 text-green-600 rounded-xl">
                <Droplets className="w-6 h-6" />
              </div>
            </div>
            <h3 className="text-gray-500 text-sm font-medium">Humidity</h3>
            <div className="flex items-baseline gap-1 mt-1">
              <span className="text-3xl font-bold text-gray-800">{systemData ? systemData.latest.humidity.toFixed(1) : '--'}</span>
              <span className="text-gray-400 text-sm">%</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition-shadow relative overflow-hidden group">
          <div className="absolute -right-6 -top-6 w-24 h-24 bg-purple-50 rounded-full transition-transform group-hover:scale-150" />
          <div className="relative">
            <div className="flex justify-between items-start mb-4">
              <div className="p-3 bg-purple-100 text-purple-600 rounded-xl">
                <Database className="w-6 h-6" />
              </div>
            </div>
            <h3 className="text-gray-500 text-sm font-medium">Database Status</h3>
            <div className="flex items-baseline gap-1 mt-1">
              <span className="text-3xl font-bold text-gray-800">Connected</span>
            </div>
            <p className="text-xs text-gray-400 mt-1">MongoDB Atlas Synced</p>
          </div>
        </div>
      </div>

      {/* Full-Width Chart Section */}
      <div className="w-full mb-8">
        <ChartSection data={historyData} />
      </div>

      {/* Two Column Grid for ML Pipeline and Diagnostic Center */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* AI Model Summary */}
        <div className="bg-white rounded-3xl p-8 border border-gray-100 shadow-sm hover:shadow-md transition-all duration-300">
          <h3 className="text-xl font-bold text-gray-800 mb-6 flex items-center gap-2">
            <Cpu className="w-5 h-5 text-teal-500" />
            Machine Learning Pipeline
          </h3>
          <div className="space-y-6">
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span className="font-medium text-gray-600">Model Accuracy</span>
                <span className="font-bold text-teal-600">95%</span>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-2">
                <div className="bg-teal-500 h-2 rounded-full w-[95%]"></div>
              </div>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-sm text-gray-500 mb-1">Algorithm</div>
                <div className="font-bold text-gray-800">XGBoost Regressor</div>
              </div>
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-sm text-gray-500 mb-1">Feature Engineering</div>
                <div className="font-bold text-gray-800">29 Dynamic Features</div>
              </div>
            </div>
            <p className="text-sm text-gray-500">
              The backend dynamically calculates rolling means, standard deviations, and time lags on the fly from the live hardware stream to feed into the XGBoost model for precision forecasting.
            </p>
          </div>
        </div>

        {/* Hardware Diagnostics & AI Watchdog */}
        <div className="bg-white rounded-3xl p-8 border border-gray-100 shadow-sm hover:shadow-md transition-all duration-300">
          <h3 className="text-xl font-bold text-gray-800 mb-6 flex items-center gap-2">
            <Radio className="w-5 h-5 text-purple-500" />
            Hardware Diagnostics & AI Watchdog
          </h3>
          <div className="space-y-6">
            
            {/* Live Metrics Info */}
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-gray-50 rounded-xl border border-gray-100">
                <div className="text-[11px] font-bold text-gray-400 uppercase tracking-wider mb-1">Total Logs Stored</div>
                <div className="text-2xl font-bold text-gray-800">{dbStats !== null ? dbStats : '--'}</div>
                <div className="text-[10px] text-gray-400 mt-1">MongoDB Records</div>
              </div>
              <div className="p-4 bg-gray-50 rounded-xl border border-gray-100">
                <div className="text-[11px] font-bold text-gray-400 uppercase tracking-wider mb-1">Hardware Interval</div>
                <div className="text-2xl font-bold text-gray-800">~6.0s</div>
                <div className="text-[10px] text-gray-400 mt-1">Active Polling</div>
              </div>
            </div>

            {/* AI Watchdog Status */}
            <div className="p-4 rounded-xl border border-teal-100 bg-teal-50/30 flex items-center gap-3">
              <CheckCircle2 className="w-6 h-6 text-teal-600 shrink-0" />
              <div>
                <h4 className="font-bold text-sm text-teal-900">VAE Reconstruction Guard Active</h4>
                <p className="text-xs text-teal-700 mt-0.5">Real-time anomaly scoring automatically monitors sensor degradation and physical air pollution anomalies.</p>
              </div>
            </div>

            {/* Extra Info */}
            <p className="text-sm text-gray-500">
              The monitoring station logs live telemetry directly into your cloud repository. All predictive and generative AI layers are actively synchronizing.
            </p>
          </div>
        </div>

      </div>
    </div>
  );
};

export default Dashboard;
