import React from 'react';
import { ShoppingCart, Smartphone, Flame, Shield, Search, Menu, X } from 'lucide-react';
import { useCart } from '../context/CartContext';

interface NavbarProps {
  currentView: string;
  setCurrentView: (v: string) => void;
}

export const Navbar: React.FC<NavbarProps> = ({ currentView, setCurrentView }) => {
  const { totalCount, isCartOpen, setIsCartOpen, currency, setCurrency } = useCart();
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);

  return (
    <header className="sticky top-0 z-40 bg-[#08090d]/95 backdrop-blur-md border-b border-[#232738]">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand Logo */}
        <div 
          onClick={() => setCurrentView('home')} 
          className="flex items-center gap-3 cursor-pointer group"
        >
          <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-red-600 to-red-800 flex items-center justify-center shadow-glow group-hover:scale-105 transition-transform border border-red-500/50">
            <Flame className="w-6 h-6 text-white" />
          </div>
          <div>
            <span className="font-orbitron font-black text-xl tracking-wider text-white flex items-center gap-1.5">
              SENSI<span className="text-red-500">STORE</span>
            </span>
            <span className="block text-[10px] text-slate-400 font-mono tracking-widest uppercase -mt-1">
              Esports Sensitivity
            </span>
          </div>
        </div>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex items-center gap-1 lg:gap-2">
          <button
            onClick={() => setCurrentView('home')}
            className={`px-3 py-2 rounded-md text-sm font-semibold transition-colors ${
              currentView === 'home' ? 'text-red-500 bg-red-500/10' : 'text-slate-300 hover:text-white hover:bg-slate-800/50'
            }`}
          >
            Home
          </button>
          <button
            onClick={() => setCurrentView('products')}
            className={`px-3 py-2 rounded-md text-sm font-semibold transition-colors ${
              currentView === 'products' ? 'text-red-500 bg-red-500/10' : 'text-slate-300 hover:text-white hover:bg-slate-800/50'
            }`}
          >
            All Sensi
          </button>
          <button
            onClick={() => setCurrentView('device-finder')}
            className={`px-3 py-2 rounded-md text-sm font-semibold transition-colors flex items-center gap-1.5 ${
              currentView === 'device-finder' ? 'text-red-500 bg-red-500/10' : 'text-slate-300 hover:text-white hover:bg-slate-800/50'
            }`}
          >
            <Smartphone className="w-4 h-4 text-red-500" />
            Device Finder
          </button>
          <button
            onClick={() => setCurrentView('account')}
            className={`px-3 py-2 rounded-md text-sm font-semibold transition-colors ${
              currentView === 'account' ? 'text-red-500 bg-red-500/10' : 'text-slate-300 hover:text-white hover:bg-slate-800/50'
            }`}
          >
            My Orders
          </button>
          <button
            onClick={() => setCurrentView('admin')}
            className={`px-3 py-2 rounded-md text-xs font-semibold uppercase tracking-wider text-slate-400 hover:text-white hover:bg-slate-800/50 flex items-center gap-1 ${
              currentView === 'admin' ? 'text-red-400 bg-red-500/10' : ''
            }`}
          >
            <Shield className="w-3.5 h-3.5" />
            Admin
          </button>
        </nav>

        {/* Right Actions: Currency Toggle + Cart */}
        <div className="flex items-center gap-3">
          {/* Currency Switcher */}
          <div className="flex items-center bg-[#10121a] border border-[#232738] rounded-lg p-0.5 text-xs font-mono font-bold">
            <button
              onClick={() => setCurrency('INR')}
              className={`px-2 py-1 rounded transition-colors ${
                currency === 'INR' ? 'bg-red-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'
              }`}
            >
              ₹ INR
            </button>
            <button
              onClick={() => setCurrency('USD')}
              className={`px-2 py-1 rounded transition-colors ${
                currency === 'USD' ? 'bg-red-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'
              }`}
            >
              $ USD
            </button>
          </div>

          {/* Cart Trigger */}
          <button
            onClick={() => setIsCartOpen(!isCartOpen)}
            className="relative p-2.5 rounded-lg bg-[#10121a] border border-[#232738] hover:border-red-500/60 text-slate-200 hover:text-white transition-all shadow-sm"
            aria-label="View Shopping Cart"
          >
            <ShoppingCart className="w-5 h-5" />
            {totalCount > 0 && (
              <span className="absolute -top-1 -right-1 bg-red-600 text-white font-mono text-[11px] font-bold w-5 h-5 rounded-full flex items-center justify-center shadow-glow animate-pulse">
                {totalCount}
              </span>
            )}
          </button>

          {/* Mobile hamburger toggle */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-2 rounded-lg text-slate-300 hover:text-white hover:bg-slate-800/60"
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer Menu */}
      {mobileMenuOpen && (
        <div className="md:hidden bg-[#10121a] border-b border-[#232738] px-4 pt-2 pb-4 space-y-1">
          <button
            onClick={() => { setCurrentView('home'); setMobileMenuOpen(false); }}
            className="block w-full text-left px-3 py-2 rounded-md font-semibold text-slate-200 hover:bg-slate-800"
          >
            Home
          </button>
          <button
            onClick={() => { setCurrentView('products'); setMobileMenuOpen(false); }}
            className="block w-full text-left px-3 py-2 rounded-md font-semibold text-slate-200 hover:bg-slate-800"
          >
            All Sensi Packages
          </button>
          <button
            onClick={() => { setCurrentView('device-finder'); setMobileMenuOpen(false); }}
            className="block w-full text-left px-3 py-2 rounded-md font-semibold text-red-400 hover:bg-slate-800 flex items-center gap-2"
          >
            <Smartphone className="w-4 h-4" />
            Device Finder
          </button>
          <button
            onClick={() => { setCurrentView('account'); setMobileMenuOpen(false); }}
            className="block w-full text-left px-3 py-2 rounded-md font-semibold text-slate-200 hover:bg-slate-800"
          >
            My Orders & Downloads
          </button>
          <button
            onClick={() => { setCurrentView('admin'); setMobileMenuOpen(false); }}
            className="block w-full text-left px-3 py-2 rounded-md font-semibold text-slate-400 hover:bg-slate-800"
          >
            Admin Management
          </button>
        </div>
      )}
    </header>
  );
};
