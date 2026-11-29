import React from 'react';
import { Home, Layers, Smartphone, Download, User } from 'lucide-react';

interface MobileNavProps {
  currentView: string;
  setCurrentView: (v: string) => void;
}

export const MobileNav: React.FC<MobileNavProps> = ({ currentView, setCurrentView }) => {
  const navItems = [
    { id: 'home', label: 'Home', icon: Home },
    { id: 'products', label: 'Shop', icon: Layers },
    { id: 'device-finder', label: 'Device', icon: Smartphone },
    { id: 'account', label: 'Orders', icon: Download },
  ];

  return (
    <nav className="md:hidden fixed bottom-0 left-0 right-0 z-40 bg-[#08090d]/95 backdrop-blur-md border-t border-[#232738] h-16 px-4 flex items-center justify-around">
      {navItems.map(item => {
        const Icon = item.icon;
        const isActive = currentView === item.id;
        return (
          <button
            key={item.id}
            onClick={() => setCurrentView(item.id)}
            className={`flex flex-col items-center justify-center w-16 h-full transition-colors ${
              isActive ? 'text-red-500 font-bold' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Icon className={`w-5 h-5 ${isActive ? 'scale-110 drop-shadow-[0_0_8px_rgba(239,68,68,0.6)]' : ''}`} />
            <span className="text-[11px] mt-1 font-rajdhani">{item.label}</span>
          </button>
        );
      })}
    </nav>
  );
};
