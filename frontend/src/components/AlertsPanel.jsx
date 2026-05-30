import React from 'react';

const alertsData = [
  {
    id: 1,
    severity: 'High',
    message: 'CO level exceeds safe threshold: 24 ppm',
    time: '2:18:57 PM',
    color: 'bg-red-400',
    badgeColor: 'bg-red-500 text-white',
  },
  {
    id: 2,
    severity: 'Medium',
    message: 'CO₂ level exceeds safe threshold: 480 ppm',
    time: '2:18:45 PM',
    color: 'bg-yellow-400',
    badgeColor: 'bg-yellow-400 text-yellow-900',
  },
];

const AlertsPanel = () => {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mt-8">
      <h3 className="text-lg font-semibold text-gray-800 mb-6">Recent Alerts</h3>
      <div className="space-y-6 relative before:absolute before:inset-0 before:ml-2 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-gray-200 before:to-transparent">
        {alertsData.map((alert, index) => (
          <div key={alert.id} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active">
            {/* Timeline Marker */}
            <div className={`flex items-center justify-center w-4 h-4 rounded-full border-4 border-white ${alert.color} text-slate-500 absolute left-0 md:left-1/2 -translate-x-1/2 shadow shrink-0 z-10`}></div>
            
            {/* Alert Content */}
            <div className="w-[calc(100%-2rem)] md:w-[calc(50%-2rem)] ml-8 md:ml-0 p-4 rounded-xl border border-gray-100 shadow-sm bg-white hover:shadow-md transition-shadow">
              <div className="flex items-center justify-between mb-2">
                <span className={`text-xs font-bold px-2 py-1 rounded-full ${alert.badgeColor}`}>
                  {alert.severity}
                </span>
                <span className="text-xs font-medium text-gray-400">{alert.time}</span>
              </div>
              <p className="text-sm text-gray-600 font-medium">
                {alert.message}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default AlertsPanel;
