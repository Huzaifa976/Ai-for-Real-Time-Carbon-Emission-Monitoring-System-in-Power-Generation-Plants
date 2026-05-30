import React, { useState, useEffect } from 'react';
import { 
  Sparkles, 
  Wind, 
  Thermometer, 
  CloudRain, 
  Leaf, 
  TrendingUp, 
  TrendingDown, 
  Activity, 
  AlertTriangle, 
  CheckCircle, 
  RefreshCw,
  Zap,
  ArrowRight
} from 'lucide-react';

const IconMap = {
  Wind: Wind,
  Thermometer: Thermometer,
  CloudRain: CloudRain,
  Leaf: Leaf,
  TrendingUp: TrendingUp,
  TrendingDown: TrendingDown,
  Zap: Zap,
  AlertTriangle: AlertTriangle
};

const AISuggestions = () => {
  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const fetchSuggestions = async (silent = false) => {
    if (!silent) setIsLoading(true);
    else setIsRefreshing(true);
    
    setError(null);
    try {
      const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
      const response = await fetch(`${backendUrl}/suggestions`, { cache: 'no-store' });
      if (!response.ok) throw new Error('Failed to retrieve AI recommendations from backend.');
      
      const result = await response.json();
      if (result.status === 'success') {
        setData(result);
      } else {
        throw new Error(result.message || 'Unknown server error');
      }
    } catch (err) {
      console.error("Suggestions fetch error:", err);
      setError(err.message || "Could not connect to the backend server.");
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchSuggestions();
    
    // Automatically poll every 5 seconds to keep recommendations perfectly in sync with the hardware data stream
    const interval = setInterval(() => {
      fetchSuggestions(true);
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const getPriorityColors = (priority) => {
    switch (priority?.toLowerCase()) {
      case 'high':
        return {
          bg: 'bg-red-50 text-red-700 border-red-100',
          badge: 'bg-red-100 text-red-800',
          iconBg: 'bg-red-500 text-white',
          border: 'border-l-4 border-l-red-500'
        };
      case 'medium':
        return {
          bg: 'bg-yellow-50 text-yellow-700 border-yellow-100',
          badge: 'bg-yellow-100 text-yellow-800',
          iconBg: 'bg-yellow-500 text-white',
          border: 'border-l-4 border-l-yellow-500'
        };
      case 'low':
      default:
        return {
          bg: 'bg-green-50 text-green-700 border-green-100',
          badge: 'bg-green-100 text-green-800',
          iconBg: 'bg-green-500 text-white',
          border: 'border-l-4 border-l-green-500'
        };
    }
  };

  const getRiskDetails = (risk) => {
    switch (risk?.toLowerCase()) {
      case 'high':
        return {
          color: 'text-red-500',
          bg: 'bg-red-500/10 border-red-500/20 text-red-400',
          desc: 'Immediate actions needed. Health standards and emission thresholds exceeded.'
        };
      case 'medium':
        return {
          color: 'text-amber-500',
          bg: 'bg-amber-500/10 border-amber-500/20 text-amber-400',
          desc: 'Caution. CO₂ levels are rising or climate metrics are diverging.'
        };
      case 'low':
      default:
        return {
          color: 'text-green-500',
          bg: 'bg-green-500/10 border-green-500/20 text-green-400',
          desc: 'Optimal. Environment parameters are stable and safe.'
        };
    }
  };

  const getTrendIcon = (trend) => {
    switch (trend?.toLowerCase()) {
      case 'rising':
        return <TrendingUp className="w-6 h-6 text-red-500" />;
      case 'falling':
        return <TrendingDown className="w-6 h-6 text-green-500" />;
      default:
        return <Activity className="w-6 h-6 text-teal-500" />;
    }
  };

  const getTrendBadge = (trend) => {
    switch (trend?.toLowerCase()) {
      case 'rising':
        return 'bg-red-500/10 text-red-400 border border-red-500/20';
      case 'falling':
        return 'bg-green-500/10 text-green-400 border border-green-500/20';
      default:
        return 'bg-teal-500/10 text-teal-400 border border-teal-500/20';
    }
  };

  return (
    <div className="max-w-7xl mx-auto animate-in fade-in duration-500">
      
      {/* Title Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-8">
        <div>
          <h2 className="text-3xl font-bold text-gray-800 tracking-tight flex items-center gap-2">
            <Sparkles className="w-8 h-8 text-teal-500 fill-teal-500/10" />
            AI Emission Control Suggestions
          </h2>
          <p className="text-gray-500 mt-1">Real-time mitigation guidance powered by live sensors and XGBoost forecasts</p>
        </div>
        
        <div className="flex items-center gap-3">
          <span className={`px-4 py-2 rounded-full flex items-center gap-2 font-medium text-sm border ${
            data?.is_active 
              ? 'bg-green-50 text-green-700 border-green-200' 
              : data?.metrics && data.metrics.co2 > 0
                ? 'bg-amber-50 text-amber-700 border-amber-200'
                : 'bg-red-50 text-red-700 border-red-200'
          }`}>
            <div className={`w-2.5 h-2.5 rounded-full ${
              data?.is_active 
                ? 'bg-green-500 animate-pulse' 
                : data?.metrics && data.metrics.co2 > 0
                  ? 'bg-amber-500'
                  : 'bg-red-500'
            }`} />
            {data?.is_active 
              ? 'Hardware Streaming Active' 
              : data?.metrics && data.metrics.co2 > 0
                ? 'System Offline (Showing Last Recorded Data)'
                : 'Waiting for Data Stream'}
          </span>
          
          <button
            onClick={() => fetchSuggestions(false)}
            disabled={isLoading || isRefreshing}
            className="p-2.5 rounded-xl border border-gray-200 hover:bg-gray-50 active:scale-95 transition-all text-gray-600 bg-white shadow-sm flex items-center gap-2"
            title="Refresh recommendations"
          >
            <RefreshCw className={`w-5 h-5 ${isRefreshing ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="flex flex-col items-center justify-center py-20 bg-white rounded-2xl border border-gray-100 shadow-sm">
          <div className="w-12 h-12 border-4 border-teal-500/20 border-t-teal-500 rounded-full animate-spin mb-4" />
          <p className="text-gray-500 font-medium">Running prediction models & compiling suggestions...</p>
        </div>
      ) : error ? (
        <div className="p-8 bg-red-50 border border-red-200 rounded-2xl text-red-800 max-w-2xl mx-auto shadow-sm">
          <div className="flex gap-3">
            <AlertTriangle className="w-6 h-6 text-red-500 shrink-0" />
            <div>
              <h4 className="font-bold text-lg mb-1">Server Communication Error</h4>
              <p className="text-red-700 mb-4">{error}</p>
              <button 
                onClick={() => fetchSuggestions()}
                className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-xl font-medium text-sm transition-all"
              >
                Try Reconnecting
              </button>
            </div>
          </div>
        </div>
      ) : !data || (!data.is_active && (!data.metrics || data.metrics.co2 === 0)) ? (
        <div className="flex flex-col items-center justify-center py-16 bg-white rounded-2xl border border-gray-100 shadow-sm px-6 max-w-3xl mx-auto">
          <div className="p-4 bg-amber-50 text-amber-500 rounded-2xl mb-4">
            <Activity className="w-10 h-10 animate-pulse" />
          </div>
          <h3 className="text-xl font-bold text-gray-800 mb-2">No Active Data Stream</h3>
          <p className="text-gray-500 text-center max-w-md mb-6">
            The AI suggestions engine requires live hardware telemetry or historical database logs to run predictions and produce environmental advice. Please ensure the ESP32 transmitter is running.
          </p>
          <div className="flex flex-col sm:flex-row gap-3">
            <button 
              onClick={() => fetchSuggestions()}
              className="px-5 py-2.5 bg-teal-500 hover:bg-teal-600 text-white font-medium rounded-xl shadow-lg shadow-teal-500/20 transition-all text-sm"
            >
              Verify Stream Connection
            </button>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Left Column: Diagnostics Card & AI Forecast */}
          <div className="lg:col-span-1 space-y-6">
            
            {/* Risk Assessment Diagnostic */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
              <h3 className="text-lg font-bold text-gray-800 mb-4">Risk Diagnostics</h3>
              
              <div className="space-y-4">
                <div className="flex items-center justify-between border-b border-gray-50 pb-3">
                  <span className="text-sm text-gray-500">Current CO₂ Level</span>
                  <span className="font-bold text-gray-800 font-mono">{data.metrics.co2.toFixed(1)} ppm</span>
                </div>
                <div className="flex items-center justify-between border-b border-gray-50 pb-3">
                  <span className="text-sm text-gray-500">AI CO₂ Forecast</span>
                  <span className="font-bold text-teal-600 font-mono">
                    {data.metrics.predicted_co2 ? `${data.metrics.predicted_co2.toFixed(1)} ppm` : '--'}
                  </span>
                </div>
                <div className="flex items-center justify-between border-b border-gray-50 pb-3">
                  <span className="text-sm text-gray-500">Ambient Temperature</span>
                  <span className="font-bold text-gray-800 font-mono">{data.metrics.temperature.toFixed(1)} °C</span>
                </div>
                <div className="flex items-center justify-between pb-1">
                  <span className="text-sm text-gray-500">Relative Humidity</span>
                  <span className="font-bold text-gray-800 font-mono">{data.metrics.humidity.toFixed(1)} %</span>
                </div>
              </div>
            </div>

            {/* AI Summary Assessment Card */}
            <div className="bg-[#1e2335] text-white rounded-2xl p-6 shadow-lg relative overflow-hidden group">
              <div className="absolute top-0 right-0 w-32 h-32 bg-teal-500/15 rounded-bl-full blur-2xl transition-all" />
              
              <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                <Activity className="w-5 h-5 text-teal-400" />
                AI Forecast Analysis
              </h3>

              <div className="space-y-6 relative z-10">
                <div>
                  <span className="text-xs text-gray-400 uppercase tracking-wider block mb-1">Risk Status</span>
                  <div className="flex items-center gap-2">
                    <span className={`px-2.5 py-0.5 rounded-md font-bold text-xs uppercase ${getRiskDetails(data.analysis.risk_level).bg}`}>
                      {data.analysis.risk_level} Risk
                    </span>
                  </div>
                  <p className="text-xs text-gray-300 mt-2 leading-relaxed">
                    {data.analysis.risk_desc}
                  </p>
                </div>

                <div>
                  <span className="text-xs text-gray-400 uppercase tracking-wider block mb-1">Prediction Trend</span>
                  <div className="flex items-center gap-2.5">
                    {getTrendIcon(data.analysis.trend)}
                    <span className={`px-2.5 py-0.5 rounded-md font-bold text-xs uppercase ${getTrendBadge(data.analysis.trend)}`}>
                      {data.analysis.trend}
                    </span>
                  </div>
                  <p className="text-xs text-gray-300 mt-2 leading-relaxed font-medium">
                    {data.analysis.trend_desc}
                  </p>
                </div>

                {data.metrics.predicted_co2 && (
                  <div className="border-t border-gray-800 pt-4 mt-2">
                    <div className="flex items-center justify-between text-xs text-gray-400">
                      <span>Now</span>
                      <span>XGBoost Trend</span>
                      <span>Next Reading</span>
                    </div>
                    <div className="flex items-center justify-between mt-1">
                      <span className="font-bold text-sm text-gray-300">{data.metrics.co2.toFixed(0)} ppm</span>
                      <ArrowRight className="w-4 h-4 text-teal-400 animate-pulse" />
                      <span className="font-bold text-sm text-teal-400">{data.metrics.predicted_co2.toFixed(0)} ppm</span>
                    </div>
                  </div>
                )}
              </div>
            </div>

          </div>

          {/* Right Column: AI Actionable Suggestions */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 md:p-8">
              <h3 className="text-xl font-bold text-gray-800 mb-6 flex items-center gap-2">
                <CheckCircle className="w-6 h-6 text-teal-500" />
                Actionable Recommendations
              </h3>

              <div className="space-y-4">
                {data.suggestions && data.suggestions.length > 0 ? (
                  data.suggestions.map((item, idx) => {
                    const styling = getPriorityColors(item.priority);
                    const SpecificIcon = IconMap[item.icon] || Sparkles;

                    return (
                      <div 
                        key={idx} 
                        className={`flex gap-4 p-5 rounded-xl border border-gray-100 transition-all duration-300 hover:shadow-md ${styling.border} bg-white`}
                      >
                        <div className={`p-3 rounded-xl shrink-0 w-12 flex items-center justify-center ${styling.iconBg}`}>
                          <SpecificIcon className="w-6 h-6" />
                        </div>
                        
                        <div className="space-y-1.5 flex-1">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="text-xs font-bold uppercase tracking-wider text-gray-400">
                              {item.category}
                            </span>
                            <span className={`px-2 py-0.5 rounded text-xs font-bold uppercase ${styling.badge}`}>
                              {item.priority} Priority
                            </span>
                          </div>
                          
                          <h4 className="text-base font-bold text-gray-800">
                            {item.title}
                          </h4>
                          
                          <p className="text-sm text-gray-500 leading-relaxed">
                            {item.desc}
                          </p>
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <div className="flex flex-col items-center justify-center py-12 text-gray-400">
                    <CheckCircle className="w-12 h-12 text-green-400 mb-3" />
                    <p className="font-semibold text-gray-600">No immediate hazards detected!</p>
                    <p className="text-xs mt-1">Telemetry parameters are well within their thresholds.</p>
                  </div>
                )}
              </div>
            </div>
          </div>

        </div>
      )}
    </div>
  );
};

export default AISuggestions;
