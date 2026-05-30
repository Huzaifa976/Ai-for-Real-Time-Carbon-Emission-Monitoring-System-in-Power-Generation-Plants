import React, { useState, useEffect } from 'react';
import { 
  FlaskConical, 
  Cpu, 
  Download, 
  RefreshCw, 
  AlertTriangle, 
  CheckCircle,
  TrendingUp,
  Database,
  Sliders,
  LineChart as ChartIcon
} from 'lucide-react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';

const AIResearchLab = () => {
  // VAE Anomaly Detection State
  const [suggestionsData, setSuggestionsData] = useState(null);
  const [isLoadingVAE, setIsLoadingVAE] = useState(true);
  const [isRefreshingVAE, setIsRefreshingVAE] = useState(false);
  
  // GAN State
  const [numSamples, setNumSamples] = useState(100);
  const [ganData, setGanData] = useState([]);
  const [isGeneratingGAN, setIsGeneratingGAN] = useState(false);
  const [ganError, setGanError] = useState(null);

  const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';

  const fetchVAEData = async (silent = false) => {
    if (!silent) setIsLoadingVAE(true);
    else setIsRefreshingVAE(true);
    
    try {
      const response = await fetch(`${backendUrl}/suggestions`, { cache: 'no-store' });
      if (!response.ok) throw new Error('Failed to retrieve anomaly data.');
      const result = await response.json();
      if (result.status === 'success') {
        setSuggestionsData(result);
      }
    } catch (err) {
      console.error("Error fetching VAE anomaly data:", err);
    } finally {
      setIsLoadingVAE(false);
      setIsRefreshingVAE(false);
    }
  };

  useEffect(() => {
    fetchVAEData();
    
    // Poll VAE status every 5 seconds to match the live sensor stream
    const interval = setInterval(() => {
      fetchVAEData(true);
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const handleGenerateGAN = async () => {
    setIsGeneratingGAN(true);
    setGanError(null);
    try {
      const response = await fetch(`${backendUrl}/generate-synthetic?samples=${numSamples}`);
      if (!response.ok) throw new Error('Failed to generate synthetic dataset.');
      const result = await response.json();
      if (result.status === 'success') {
        // Format data for Recharts
        const formatted = result.data.map((row, index) => ({
          name: `Sample ${index + 1}`,
          CO2: row.co2,
          Temp: row.temperature,
          Hum: row.humidity
        }));
        setGanData(formatted);
      } else {
        throw new Error(result.message || 'Server error generating data');
      }
    } catch (err) {
      console.error("Error generating synthetic data:", err);
      setGanError(err.message || 'Could not connect to generator.');
    } finally {
      setIsGeneratingGAN(false);
    }
  };

  const handleDownloadCSV = () => {
    if (!ganData || ganData.length === 0) return;
    
    // Create CSV header & rows
    const headers = ["Sample Index", "CO2_Emission (ppm)", "Temperature (C)", "Humidity (%)"];
    const csvRows = [headers.join(",")];
    
    ganData.forEach((row, index) => {
      csvRows.push([index + 1, row.CO2, row.Temp, row.Hum].join(","));
    });
    
    const csvContent = "data:text/csv;charset=utf-8," + csvRows.join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `synthetic_co2_telemetry_x${numSamples}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const anomalyScore = suggestionsData?.analysis?.anomaly_score ?? 0.0;
  const isAnomaly = suggestionsData?.analysis?.is_anomaly ?? false;
  const anomalyThreshold = 0.15;
  const co2 = suggestionsData?.metrics?.co2 ?? 0.0;
  const temp = suggestionsData?.metrics?.temperature ?? 0.0;
  const hum = suggestionsData?.metrics?.humidity ?? 0.0;

  // Calculate percentage of reconstruction error relative to threshold for progress bar
  const scorePercent = Math.min((anomalyScore / anomalyThreshold) * 100, 100);

  return (
    <div className="p-8 bg-[#f8fafc] min-h-screen">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-extrabold text-[#1e293b] flex items-center gap-3">
            <FlaskConical className="w-8 h-8 text-teal-600 animate-pulse" />
            AI Research & Deep Learning Lab
          </h1>
          <p className="text-gray-500 mt-1 text-sm">
            Explore advanced neural networks (VAE & GAN) running on your carbon telemetry pipeline.
          </p>
        </div>
        <button 
          onClick={() => fetchVAEData()}
          disabled={isRefreshingVAE}
          className="flex items-center gap-2 bg-white border border-gray-200 px-4 py-2 rounded-xl text-sm font-medium text-gray-700 shadow-sm hover:bg-gray-50 transition-all duration-300 disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${isRefreshingVAE ? 'animate-spin' : ''}`} />
          {isRefreshingVAE ? 'Refreshing...' : 'Refresh VAE'}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Left Column: VAE Anomaly Detection (5 cols) */}
        <div className="lg:col-span-5 flex flex-col gap-6">
          <div className="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-all duration-300">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 bg-purple-50 text-purple-600 rounded-xl">
                <Cpu className="w-6 h-6" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-gray-900">Variational Autoencoder (VAE)</h2>
                <p className="text-xs text-gray-400">Real-time Anomaly Detection</p>
              </div>
            </div>

            <p className="text-sm text-gray-600 leading-relaxed mb-6">
              Our PyTorch VAE compresses the live 3D sensor reading <span className="font-semibold text-gray-800">[CO₂, Temp, Humidity]</span> into a latent space and reconstructs it. A high reconstruction error flags structural anomalies like sensor drift or environmental hazards.
            </p>

            {isLoadingVAE ? (
              <div className="flex flex-col items-center justify-center py-10">
                <RefreshCw className="w-8 h-8 text-purple-500 animate-spin mb-2" />
                <span className="text-sm text-gray-400">Loading VAE state...</span>
              </div>
            ) : (
              <div className="space-y-6">
                
                {/* Status Indicator */}
                <div className={`p-4 rounded-xl border flex items-center gap-4 ${
                  isAnomaly 
                    ? 'bg-red-50 border-red-100 text-red-800' 
                    : 'bg-green-50 border-green-100 text-green-800'
                }`}>
                  {isAnomaly ? (
                    <AlertTriangle className="w-8 h-8 text-red-500 shrink-0 animate-bounce" />
                  ) : (
                    <CheckCircle className="w-8 h-8 text-green-500 shrink-0" />
                  )}
                  <div>
                    <h3 className="font-bold text-sm">
                      {isAnomaly ? 'ANOMALOUS DATA DETECTED' : 'SYSTEM STATUS NORMAL'}
                    </h3>
                    <p className="text-xs mt-0.5 opacity-90">
                      {isAnomaly 
                        ? 'Sensor readings diverge heavily from historical trends. Inspect hardware.' 
                        : 'Reconstruction error is well within safe bounds.'}
                    </p>
                  </div>
                </div>

                {/* Meter Score */}
                <div className="space-y-2">
                  <div className="flex justify-between text-xs font-semibold text-gray-500">
                    <span>Reconstruction Loss (MSE)</span>
                    <span className={isAnomaly ? 'text-red-600 font-bold' : 'text-purple-600'}>
                      {anomalyScore.toFixed(4)} / {anomalyThreshold}
                    </span>
                  </div>
                  <div className="w-full bg-gray-100 h-3 rounded-full overflow-hidden">
                    <div 
                      className={`h-full transition-all duration-500 ${isAnomaly ? 'bg-red-500 shadow-lg shadow-red-500/50' : 'bg-purple-500'}`} 
                      style={{ width: `${scorePercent}%` }}
                    />
                  </div>
                  <p className="text-[10px] text-gray-400 text-right">
                    Anomaly Trigger Threshold: 0.1500
                  </p>
                </div>

                {/* Sensor Snapshot Table */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">
                  <h4 className="text-xs font-bold text-gray-700 uppercase tracking-wider mb-3 flex items-center gap-1.5">
                    <Database className="w-3.5 h-3.5 text-gray-500" />
                    Live Input Vector
                  </h4>
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div className="bg-white p-2 rounded-lg border border-gray-100">
                      <span className="block text-[10px] text-gray-400 uppercase font-semibold">CO2</span>
                      <span className="text-sm font-bold text-gray-800">{co2} ppm</span>
                    </div>
                    <div className="bg-white p-2 rounded-lg border border-gray-100">
                      <span className="block text-[10px] text-gray-400 uppercase font-semibold">Temp</span>
                      <span className="text-sm font-bold text-gray-800">{temp}°C</span>
                    </div>
                    <div className="bg-white p-2 rounded-lg border border-gray-100">
                      <span className="block text-[10px] text-gray-400 uppercase font-semibold">Humidity</span>
                      <span className="text-sm font-bold text-gray-800">{hum}%</span>
                    </div>
                  </div>
                </div>

              </div>
            )}
          </div>
        </div>

        {/* Right Column: GAN Synthetic Data Generator (7 cols) */}
        <div className="lg:col-span-7 flex flex-col gap-6">
          <div className="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-all duration-300">
            <div className="flex justify-between items-center mb-6">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-teal-50 text-teal-600 rounded-xl">
                  <Sliders className="w-6 h-6" />
                </div>
                <div>
                  <h2 className="text-lg font-bold text-gray-900">Generative Adversarial Network (GAN)</h2>
                  <p className="text-xs text-gray-400">Tabular Telemetry Generator</p>
                </div>
              </div>
            </div>

            <p className="text-sm text-gray-600 leading-relaxed mb-6">
              A Deep Generator network learns the underlying statistical distribution of your IoT sensors. Use it to bypass data scarcity by synthesizing completely new, highly realistic carbon emission logs.
            </p>

            {/* Form controls */}
            <div className="flex flex-wrap gap-4 items-end mb-6">
              <div className="flex-1 min-w-[200px]">
                <label className="block text-xs font-bold text-gray-600 uppercase tracking-wider mb-2">
                  Dataset Generation Size
                </label>
                <select 
                  value={numSamples} 
                  onChange={(e) => setNumSamples(parseInt(e.target.value))}
                  className="w-full bg-gray-50 border border-gray-200 px-4 py-2.5 rounded-xl text-sm font-medium text-gray-700 focus:outline-none focus:border-teal-500 focus:bg-white transition-all duration-300"
                >
                  <option value={50}>50 samples</option>
                  <option value={100}>100 samples</option>
                  <option value={250}>250 samples</option>
                  <option value={500}>500 samples</option>
                  <option value={1000}>1000 samples</option>
                </select>
              </div>
              <button 
                onClick={handleGenerateGAN}
                disabled={isGeneratingGAN}
                className="flex items-center gap-2 bg-gradient-to-r from-teal-500 to-emerald-600 hover:from-teal-600 hover:to-emerald-700 text-white px-6 py-2.5 rounded-xl text-sm font-bold shadow-md hover:shadow-lg transition-all duration-300 disabled:opacity-50"
              >
                {isGeneratingGAN ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <TrendingUp className="w-4 h-4" />
                    Generate Telemetry
                  </>
                )}
              </button>
            </div>

            {ganError && (
              <div className="p-3 bg-red-50 text-red-700 rounded-xl border border-red-100 text-xs font-semibold mb-6 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-red-500" />
                {ganError}
              </div>
            )}

            {/* Generated Chart */}
            {ganData.length > 0 ? (
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <h3 className="text-xs font-bold text-gray-500 uppercase tracking-wider flex items-center gap-1.5">
                    <ChartIcon className="w-3.5 h-3.5 text-gray-500" />
                    Generated Distribution (First 50 Samples)
                  </h3>
                  <button 
                    onClick={handleDownloadCSV}
                    className="flex items-center gap-1.5 text-teal-600 hover:text-teal-700 font-bold text-xs bg-teal-50 px-2.5 py-1.5 rounded-lg transition-all duration-300"
                  >
                    <Download className="w-3.5 h-3.5" />
                    Export CSV
                  </button>
                </div>

                <div className="h-64 border border-gray-100 rounded-xl p-4 bg-gray-50/50">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={ganData.slice(0, 50)}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                      <XAxis dataKey="name" tick={{ fontSize: 9 }} stroke="#94a3b8" />
                      <YAxis yAxisId="left" tick={{ fontSize: 9 }} stroke="#0f766e" />
                      <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 9 }} stroke="#b45309" />
                      <Tooltip contentStyle={{ fontSize: '11px', borderRadius: '8px' }} />
                      <Legend wrapperStyle={{ fontSize: '10px', paddingTop: '10px' }} />
                      <Line yAxisId="left" type="monotone" dataKey="CO2" stroke="#0d9488" strokeWidth={2} dot={false} name="CO2 (ppm)" />
                      <Line yAxisId="right" type="monotone" dataKey="Temp" stroke="#f59e0b" strokeWidth={1.5} dot={false} name="Temp (°C)" />
                      <Line yAxisId="right" type="monotone" dataKey="Hum" stroke="#3b82f6" strokeWidth={1.5} dot={false} name="Humidity (%)" />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-16 bg-gray-50/50 rounded-xl border border-dashed border-gray-200">
                <Database className="w-12 h-12 text-gray-300 mb-3" />
                <span className="text-sm font-semibold text-gray-500">No synthetic data generated yet</span>
                <span className="text-xs text-gray-400 mt-1">Select dataset size and click generate above to trigger the GAN</span>
              </div>
            )}

          </div>
        </div>

      </div>
    </div>
  );
};

export default AIResearchLab;
