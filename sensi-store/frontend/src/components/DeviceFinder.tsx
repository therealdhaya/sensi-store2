import React, { useState } from 'react';
import { Smartphone, Apple, CheckCircle2, ChevronRight, Search, Crosshair } from 'lucide-react';
import { useDevice } from '../context/DeviceContext';

interface DeviceFinderProps {
  onSearchComplete?: () => void;
}

export const DeviceFinder: React.FC<DeviceFinderProps> = ({ onSearchComplete }) => {
  const { 
    selectedOS, setSelectedOS, 
    selectedBrand, setSelectedBrand, 
    selectedModel, setSelectedModel 
  } = useDevice();

  const brandsAndroid = ['Samsung', 'OnePlus', 'POCO', 'Xiaomi', 'ASUS', 'iQOO', 'Realme'];
  const brandsApple = ['Apple'];

  const modelsByBrand: Record<string, string[]> = {
    'Apple': ['iPhone 16 Pro Max', 'iPhone 16 Pro', 'iPhone 15 Pro Max', 'iPhone 15 Pro', 'iPhone 15', 'iPhone 14 Pro Max', 'iPhone 14', 'iPhone 13'],
    'Samsung': ['Galaxy S24 Ultra', 'Galaxy S24+', 'Galaxy S23 Ultra', 'Galaxy S23 FE', 'Galaxy A55 5G', 'Galaxy A35 5G'],
    'OnePlus': ['OnePlus 12', 'OnePlus 12R', 'OnePlus 11 5G', 'Nord CE 4 5G'],
    'POCO': ['POCO X6 Pro 5G', 'POCO F6 5G', 'POCO X5 Pro'],
    'Xiaomi': ['Redmi Note 13 Pro+ 5G', 'Xiaomi 14 Ultra', 'Xiaomi 13 Pro'],
    'ASUS': ['ROG Phone 8 Pro', 'ROG Phone 7 Ultimate', 'ROG Phone 6'],
    'iQOO': ['iQOO 12 5G', 'iQOO Neo 9 Pro', 'iQOO 11 5G'],
    'Realme': ['Realme GT 6', 'Realme 12 Pro+ 5G']
  };

  const currentBrands = selectedOS === 'ios' ? brandsApple : (selectedOS === 'android' ? brandsAndroid : [...brandsApple, ...brandsAndroid]);
  const availableModels = selectedBrand !== 'All' && modelsByBrand[selectedBrand] ? modelsByBrand[selectedBrand] : [];

  return (
    <div className="bg-gradient-to-b from-[#12141e] to-[#0c0e15] border border-red-500/30 rounded-2xl p-6 sm:p-8 shadow-card relative overflow-hidden">
      {/* Background Esports Ambient Glow */}
      <div className="absolute top-0 right-0 w-80 h-80 bg-red-600/10 rounded-full blur-3xl pointer-events-none -mr-20 -mt-20"></div>

      <div className="flex items-center gap-2 mb-2 text-red-500 font-mono text-xs font-bold tracking-widest uppercase">
        <Crosshair className="w-4 h-4 animate-spin-slow" />
        <span>Precision Device Matcher</span>
      </div>
      
      <h2 className="text-2xl sm:text-3xl font-black text-white font-rajdhani uppercase tracking-wide">
        FIND YOUR DEVICE SENSI
      </h2>
      <p className="text-sm text-slate-400 mb-6 max-w-xl">
        Select your phone brand and exact model to view verified Free Fire drag sensitivity, scope calibrations, and DPI presets.
      </p>

      {/* Step 1: Operating System Selection */}
      <div className="mb-6">
        <label className="block text-xs font-mono font-semibold text-slate-300 uppercase tracking-wider mb-2">
          Step 1: Choose Operating System
        </label>
        <div className="grid grid-cols-2 gap-3 max-w-md">
          <button
            onClick={() => { setSelectedOS('android'); setSelectedBrand('Samsung'); }}
            className={`p-3.5 rounded-xl border flex items-center justify-center gap-3 font-rajdhani font-bold text-base transition-all ${
              selectedOS === 'android'
                ? 'bg-red-500/15 border-red-500 text-white shadow-glow/40'
                : 'bg-[#181b26] border-[#232738] text-slate-400 hover:text-white hover:border-slate-600'
            }`}
          >
            <Smartphone className="w-5 h-5 text-emerald-400" />
            <span>Android</span>
          </button>
          
          <button
            onClick={() => { setSelectedOS('ios'); setSelectedBrand('Apple'); }}
            className={`p-3.5 rounded-xl border flex items-center justify-center gap-3 font-rajdhani font-bold text-base transition-all ${
              selectedOS === 'ios'
                ? 'bg-red-500/15 border-red-500 text-white shadow-glow/40'
                : 'bg-[#181b26] border-[#232738] text-slate-400 hover:text-white hover:border-slate-600'
            }`}
          >
            <Apple className="w-5 h-5 text-slate-200" />
            <span>iPhone / iOS</span>
          </button>
        </div>
      </div>

      {/* Step 2: Brand Selection */}
      <div className="mb-6">
        <label className="block text-xs font-mono font-semibold text-slate-300 uppercase tracking-wider mb-2">
          Step 2: Select Phone Brand
        </label>
        <div className="flex flex-wrap gap-2">
          {currentBrands.map(brand => (
            <button
              key={brand}
              onClick={() => { setSelectedBrand(brand); setSelectedModel('All'); }}
              className={`px-4 py-2 rounded-lg text-sm font-semibold transition-all ${
                selectedBrand === brand
                  ? 'bg-red-600 text-white shadow-glow/50 border border-red-400'
                  : 'bg-[#181b26] text-slate-300 border border-[#232738] hover:border-slate-600 hover:text-white'
              }`}
            >
              {brand}
            </button>
          ))}
        </div>
      </div>

      {/* Step 3: Model Selection */}
      <div className="mb-6 max-w-lg">
        <label className="block text-xs font-mono font-semibold text-slate-300 uppercase tracking-wider mb-2">
          Step 3: Select Your Model
        </label>
        {availableModels.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {availableModels.map(model => (
              <button
                key={model}
                onClick={() => setSelectedModel(model)}
                className={`p-2.5 rounded-lg text-xs font-mono text-left border flex items-center justify-between transition-all ${
                  selectedModel === model
                    ? 'bg-red-500/20 border-red-500 text-white font-bold'
                    : 'bg-[#10121a] border-[#232738] text-slate-300 hover:border-slate-600'
                }`}
              >
                <span>{model}</span>
                {selectedModel === model && <CheckCircle2 className="w-4 h-4 text-red-500" />}
              </button>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-500">Select a brand above to view models.</p>
        )}
      </div>

      {/* Search / Filter CTA */}
      <div className="flex items-center gap-3 pt-4 border-t border-[#232738]">
        <button
          onClick={() => onSearchComplete && onSearchComplete()}
          className="btn-esports-primary"
        >
          <Search className="w-4 h-4" />
          <span>Show Compatible Sensi ({selectedModel !== 'All' ? selectedModel : selectedBrand})</span>
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};
