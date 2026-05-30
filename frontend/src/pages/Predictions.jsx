import React, { useState } from 'react';
import { Cloud, Zap, ArrowRight, Activity, Thermometer, Droplets } from 'lucide-react';

const Predictions = () => {
  const [prediction, setPrediction] = useState(null);
  const [liveFeatures, setLiveFeatures] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handlePredict = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
      const response = await fetch(`${backendUrl}/predict-live`);

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Simulate slight network delay for effect
      setTimeout(() => {
        setPrediction(data.predicted_co2);
        setLiveFeatures(data.features);
        setIsLoading(false);
      }, 600);
      
    } catch (err) {
      console.error("Prediction Error:", err);
      setError(err.message || "Failed to fetch live prediction from backend.");
      setIsLoading(false);
    }
  };

  // Helper to format time safely
  const formatTime = (hour, min) => {
    return `${String(hour).padStart(2, '0')}:${String(min).padStart(2, '0')}`;
  };

  return (
    <div className="max-w-7xl mx-auto animate-in fade-in duration-500">
      <div className="flex justify-between items-end mb-8">
        <div>
          <h2 className="text-3xl font-bold text-gray-800 tracking-tight">Live AI Predictions</h2>
          <p className="text-gray-500 mt-1">Generating predictions based on current hardware stream</p>
        </div>
        <button 
          onClick={handlePredict}
          disabled={isLoading}
          className="bg-teal-500 hover:bg-teal-600 disabled:bg-teal-300 text-white px-6 py-3 rounded-xl font-medium shadow-lg shadow-teal-500/30 transition-all flex items-center gap-2"
        >
          {isLoading ? (
            <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
          ) : (
            <Zap className="w-5 h-5 fill-current" />
          )}
          <span>{isLoading ? 'Fetching Live Data...' : 'Predict on Live Data'}</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Prediction Result Card */}
        <div className="lg:col-span-1">
          <div className="bg-gradient-to-br from-gray-900 to-[#1e2335] rounded-2xl p-8 shadow-xl text-white h-full relative overflow-hidden group">
            <div className="absolute top-0 right-0 w-32 h-32 bg-teal-500/10 rounded-bl-full blur-2xl transition-all group-hover:bg-teal-500/20" />
            
            <div className="flex items-center gap-3 mb-6">
              <div className="p-3 bg-white/10 rounded-xl backdrop-blur-sm">
                <Cloud className="w-6 h-6 text-teal-400" />
              </div>
              <h3 className="text-lg font-medium text-gray-300">Predicted Future CO₂</h3>
            </div>

            {error ? (
              <div className="text-red-400 bg-red-400/10 p-4 rounded-xl border border-red-400/20 text-sm">
                {error}
              </div>
            ) : prediction !== null ? (
              <div className="animate-in slide-in-from-bottom-4 duration-500">
                <div className="flex items-baseline gap-2">
                  <span className="text-6xl font-bold tracking-tighter bg-gradient-to-r from-teal-200 to-teal-400 bg-clip-text text-transparent">
                    {prediction.toFixed(1)}
                  </span>
                  <span className="text-gray-400 font-medium text-lg">ppm</span>
                </div>
                <div className="mt-6 inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-teal-500/20 border border-teal-500/30 text-teal-300 text-sm font-medium">
                  <Activity className="w-4 h-4" />
                  Live Hardware Source
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-40 border-2 border-dashed border-gray-700 rounded-xl text-gray-500">
                <ArrowRight className="w-8 h-8 mb-2 opacity-50" />
                <p className="text-center text-sm px-4">Click the button to fetch live hardware data and run prediction</p>
              </div>
            )}
          </div>
        </div>

        {/* Input Parameters Card */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8 h-full">
            <h3 className="text-lg font-bold text-gray-800 mb-6 flex items-center gap-2">
              Hardware Parameters Used <span className="px-2 py-0.5 rounded text-xs bg-green-100 text-green-600 font-bold ml-2">LIVE</span>
            </h3>
            
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-8">
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-sm text-gray-500 mb-1 flex items-center gap-2">
                   <Activity className="w-4 h-4 text-blue-500" /> Current CO₂
                </div>
                <div className="text-xl font-bold text-gray-800">
                  {liveFeatures ? liveFeatures[7].toFixed(1) : '--'} <span className="text-sm font-normal text-gray-500">ppm</span>
                </div>
              </div>
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-sm text-gray-500 mb-1 flex items-center gap-2">
                   <Thermometer className="w-4 h-4 text-orange-500" /> Temperature
                </div>
                <div className="text-xl font-bold text-gray-800">
                  {liveFeatures ? liveFeatures[6].toFixed(1) : '--'} <span className="text-sm font-normal text-gray-500">°C</span>
                </div>
              </div>
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-sm text-gray-500 mb-1 flex items-center gap-2">
                   <Droplets className="w-4 h-4 text-teal-500" /> Humidity
                </div>
                <div className="text-xl font-bold text-gray-800">
                  {liveFeatures ? liveFeatures[5].toFixed(1) : '--'} <span className="text-sm font-normal text-gray-500">%</span>
                </div>
              </div>
              <div className="p-4 bg-gray-50 rounded-xl">
                <div className="text-sm text-gray-500 mb-1">Time Captured</div>
                <div className="text-xl font-bold text-gray-800">
                  {liveFeatures ? formatTime(liveFeatures[0], liveFeatures[1]) : '--:--'}
                </div>
              </div>
            </div>

            <div className="border-t border-gray-100 pt-6">
              <p className="text-sm text-gray-500 font-medium mb-3">Dynamically Generated Features (29 Total)</p>
              {liveFeatures ? (
                <div className="flex flex-wrap gap-2">
                  <span className="px-3 py-1 bg-gray-100 text-gray-600 rounded-md text-xs font-mono">hour: {liveFeatures[0]}</span>
                  <span className="px-3 py-1 bg-gray-100 text-gray-600 rounded-md text-xs font-mono">min: {liveFeatures[1]}</span>
                  <span className="px-3 py-1 bg-gray-100 text-gray-600 rounded-md text-xs font-mono">day_wk: {liveFeatures[3]}</span>
                  <span className="px-3 py-1 bg-gray-100 text-gray-600 rounded-md text-xs font-mono">CO2_lag_1: {liveFeatures[7].toFixed(1)}</span>
                  <span className="px-3 py-1 bg-gray-100 text-gray-600 rounded-md text-xs font-mono">CO2_lag_10: {liveFeatures[16].toFixed(1)}</span>
                  <span className="px-3 py-1 bg-gray-100 text-gray-600 rounded-md text-xs font-mono">CO2_roll_mean_5: {liveFeatures[21].toFixed(1)}</span>
                  <span className="px-3 py-1 bg-gray-100 text-gray-600 rounded-md text-xs font-mono">CO2_diff_1: {liveFeatures[25].toFixed(2)}</span>
                  <span className="px-3 py-1 bg-teal-50 text-teal-600 font-semibold rounded-md text-xs font-mono">... All 29 mapped securely</span>
                </div>
              ) : (
                <div className="text-sm text-gray-400 italic">Features will populate when prediction is generated.</div>
              )}
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};

export default Predictions;
