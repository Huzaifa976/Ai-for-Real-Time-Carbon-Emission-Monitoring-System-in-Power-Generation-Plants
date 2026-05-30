import React from 'react';

const StatCard = ({ title, value, unit, status, colorCode }) => {
  // Determine colors based on status
  let badgeColor = 'bg-gray-100 text-gray-800';
  let borderColor = 'border-gray-200';

  if (status === 'Normal') {
    badgeColor = 'bg-green-100 text-green-700';
    borderColor = 'border-green-400';
  } else if (status === 'Medium') {
    badgeColor = 'bg-yellow-100 text-yellow-700';
    borderColor = 'border-yellow-400';
  } else if (status === 'High') {
    badgeColor = 'bg-red-100 text-red-700';
    borderColor = 'border-red-400';
  }

  // Override border color if passed explicitly (from design, they might have specific colors per card)
  if (colorCode) {
    borderColor = colorCode;
  }

  return (
    <div className={`bg-white rounded-xl shadow-sm border border-gray-100 p-6 border-t-4 ${borderColor} transition-transform hover:-translate-y-1 duration-300`}>
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-gray-500 font-medium">{title}</h3>
        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${badgeColor}`}>
          {status}
        </span>
      </div>
      <div className="flex items-baseline gap-2">
        <span className="text-4xl font-bold text-gray-800">{value}</span>
        <span className="text-gray-500 font-medium">{unit}</span>
      </div>
    </div>
  );
};

export default StatCard;
