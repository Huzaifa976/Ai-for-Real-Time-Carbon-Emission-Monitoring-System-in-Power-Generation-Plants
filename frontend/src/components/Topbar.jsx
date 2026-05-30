import React, { useState, useEffect } from 'react';
import { ChevronDown } from 'lucide-react';

const Topbar = () => {
  const [isLive, setIsLive] = useState(false);

  useEffect(() => {
    const checkLiveStatus = async () => {
      try {
        const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
        const response = await fetch(`${backendUrl}/live-data`, { cache: 'no-store' });
        
        if (response.ok) {
          const result = await response.json();
          // Backend ab khud batayega ke hardware active hai ya nahi
          if (result.is_active) {
            setIsLive(true);
          } else {
            setIsLive(false);
          }
        } else {
          setIsLive(false);
        }
      } catch (error) {
        setIsLive(false);
      }
    };

    // Shuru mein ek baar check karein
    checkLiveStatus();
    
    // Har 3 second baad background mein check karta rahay
    const interval = setInterval(checkLiveStatus, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="h-20 bg-white flex items-center justify-between px-8 shadow-sm z-10 relative border-b border-gray-100">
      {/* Title / Breadcrumb can go here if needed, keeping it empty to push content to right */}
      <div></div>

      {/* Right Side Actions */}
      <div className="flex items-center gap-6">
        {/* Dropdown */}
        <div className="flex items-center gap-2 bg-teal-50 text-teal-700 px-4 py-2.5 rounded-full font-medium cursor-pointer hover:bg-teal-100 transition-colors">
          <span>ESP32 Node 1</span>
          <ChevronDown className="w-4 h-4" />
        </div>

        {/* Live Status Indicator */}
        <div className={`flex items-center gap-2 px-4 py-2.5 rounded-full border ${isLive ? 'bg-green-50 border-green-100' : 'bg-red-50 border-red-100'}`}>
          <span className="relative flex h-3 w-3">
            {isLive && (
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
            )}
            <span className={`relative inline-flex rounded-full h-3 w-3 ${isLive ? 'bg-green-500' : 'bg-red-500'}`}></span>
          </span>
          <span className={`text-sm font-semibold ${isLive ? 'text-green-700' : 'text-red-700'}`}>
            {isLive ? 'Live' : 'Offline'}
          </span>
        </div>
      </div>
    </div>
  );
};

export default Topbar;
