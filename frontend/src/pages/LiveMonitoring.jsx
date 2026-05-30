import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Activity, CloudRain, Thermometer, Cloud } from 'lucide-react';

const LiveMonitoring = () => {
  const [data, setData] = useState([]);
  const [prediction, setPrediction] = useState(null);
  const [isError, setIsError] = useState(false);

  useEffect(() => {
    // Har 2 seconds baad backend se latest data mangwaye ga
    const fetchLiveData = async () => {
      try {
        const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
        const response = await fetch(`${backendUrl}/live-data`, { cache: 'no-store' });
        if (!response.ok) throw new Error('Network response was not ok');
        
        const result = await response.json();
        if (result.status === 'success') {
          setData(result.history);
          setPrediction(result.latest_prediction);
          setIsError(false);
        }
      } catch (error) {
        console.error("Fetch error:", error);
        setIsError(true);
      }
    };

    fetchLiveData();
    const intervalId = setInterval(fetchLiveData, 2000);

    // Component unmount hone par interval clear kar dein
    return () => clearInterval(intervalId);
  }, []);

  // Latest reading nikal rahe hain taa-kay cards mein show kar sakein
  const latestReading = data.length > 0 ? data[data.length - 1] : null;

  return (
    <div className="max-w-7xl mx-auto animate-in fade-in duration-500">
      <div className="flex justify-between items-end mb-8">
        <div>
          <h2 className="text-3xl font-bold text-gray-800 tracking-tight">Live Hardware Monitoring</h2>
          <p className="text-gray-500 mt-1 flex items-center gap-2">
            <span className="relative flex h-3 w-3">
              <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${isError ? 'bg-red-400' : 'bg-green-400'}`}></span>
              <span className={`relative inline-flex rounded-full h-3 w-3 ${isError ? 'bg-red-500' : 'bg-green-500'}`}></span>
            </span>
            {isError ? 'Connection lost with backend' : 'Connected to ESP32 stream'}
          </p>
        </div>
      </div>

      {/* Top Cards for Latest Sensor Readings & AI Prediction */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex flex-col justify-between">
          <div className="flex items-center gap-2 text-gray-500 mb-2">
            <Cloud className="w-5 h-5 text-gray-400" /> Current CO₂
          </div>
          <div className="text-3xl font-bold text-gray-800">
            {latestReading ? latestReading.co2.toFixed(1) : '--'} <span className="text-lg font-normal text-gray-500">ppm</span>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex flex-col justify-between">
          <div className="flex items-center gap-2 text-gray-500 mb-2">
            <Thermometer className="w-5 h-5 text-orange-400" /> Temperature
          </div>
          <div className="text-3xl font-bold text-gray-800">
            {latestReading ? latestReading.temperature.toFixed(1) : '--'} <span className="text-lg font-normal text-gray-500">°C</span>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex flex-col justify-between">
          <div className="flex items-center gap-2 text-gray-500 mb-2">
            <CloudRain className="w-5 h-5 text-blue-400" /> Humidity
          </div>
          <div className="text-3xl font-bold text-gray-800">
            {latestReading ? latestReading.humidity.toFixed(1) : '--'} <span className="text-lg font-normal text-gray-500">%</span>
          </div>
        </div>

        <div className="bg-gradient-to-br from-teal-500 to-teal-700 rounded-xl shadow-lg p-6 flex flex-col justify-between text-white relative overflow-hidden">
          <div className="absolute -right-4 -top-4 opacity-10">
            <Activity className="w-32 h-32" />
          </div>
          <div className="flex items-center gap-2 text-teal-100 mb-2 relative z-10">
            <Activity className="w-5 h-5" /> AI Prediction (Next)
          </div>
          <div className="text-4xl font-bold relative z-10">
            {prediction ? prediction.toFixed(1) : 'Wait...'} <span className="text-lg font-normal text-teal-200">ppm</span>
          </div>
          {!prediction && data.length < 11 && (
             <div className="text-xs text-teal-200 mt-2">Gathering {11 - data.length} more readings...</div>
          )}
        </div>

      </div>

      {/* Live Chart Section */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
        <h3 className="text-lg font-bold text-gray-800 mb-6 flex items-center gap-2">
          <Activity className="w-5 h-5 text-teal-500" /> Real-time CO₂ Trend
        </h3>
        <div className="h-96 w-full">
          {data.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f0f0f0" />
                <XAxis dataKey="time" tick={{fill: '#888', fontSize: 12}} tickMargin={10} />
                <YAxis domain={['auto', 'auto']} tick={{fill: '#888', fontSize: 12}} />
                <Tooltip 
                  contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="co2" 
                  name="Live CO₂ (ppm)"
                  stroke="#14b8a6" 
                  strokeWidth={3}
                  dot={false}
                  activeDot={{ r: 8, fill: '#14b8a6', stroke: '#fff', strokeWidth: 2 }} 
                  isAnimationActive={false} // Disable animation for live scrolling effect
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-full flex items-center justify-center text-gray-400 flex-col gap-3">
              <Activity className="w-10 h-10 animate-pulse" />
              <p>Waiting for hardware data stream...</p>
            </div>
          )}
        </div>
      </div>

    </div>
  );
};

export default LiveMonitoring;
