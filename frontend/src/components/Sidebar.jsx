import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  Activity, 
  TrendingUp, 
  AlertTriangle, 
  FileText, 
  Leaf,
  Sparkles,
  FlaskConical
} from 'lucide-react';

const Sidebar = () => {
  const menuItems = [
    { name: 'Dashboard', path: '/', icon: LayoutDashboard },
    { name: 'Live Monitoring', path: '/live-monitoring', icon: Activity },
    { name: 'Predictions', path: '/predictions', icon: TrendingUp },
    { name: 'Alerts', path: '/alerts', icon: AlertTriangle },
    { name: 'Reports', path: '/reports', icon: FileText },
    { name: 'AI Suggestions', path: '/suggestions', icon: Sparkles },
    { name: 'AI Research Lab', path: '/research-lab', icon: FlaskConical },
  ];

  return (
    <div className="w-64 bg-[#1e2335] text-white h-screen fixed left-0 top-0 flex flex-col shadow-xl z-20">
      {/* Logo Area */}
      <div className="flex items-center gap-3 p-6 border-b border-gray-800">
        <Leaf className="w-8 h-8 text-green-400" />
        <h1 className="text-lg font-bold leading-tight">
          AI Carbon Emission
          <span className="block text-sm font-normal text-gray-400">Monitoring System</span>
        </h1>
      </div>

      {/* Menu Items */}
      <nav className="flex-1 py-6 px-4 space-y-2">
        {menuItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.name}
              to={item.path}
              className={({ isActive }) =>
                `w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-300 ${
                  isActive 
                    ? 'bg-teal-500/10 text-teal-400' 
                    : 'text-gray-400 hover:bg-white/5 hover:text-white'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              <span className="font-medium">{item.name}</span>
            </NavLink>
          );
        })}
      </nav>
      
      {/* Footer Area */}
      <div className="p-6 text-xs text-gray-500 border-t border-gray-800">
        &copy; 2026 AI Emission Monitor
      </div>
    </div>
  );
};

export default Sidebar;
