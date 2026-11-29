import React from 'react';
import { Shield, TrendingUp, Users, ShoppingCart, Smartphone, PackageCheck, AlertCircle } from 'lucide-react';
import { Product } from '../types';

interface AdminProps {
  products: Product[];
}

export const Admin: React.FC<AdminProps> = ({ products }) => {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-[#232738] pb-6">
        <div>
          <span className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest flex items-center gap-1.5">
            <Shield className="w-4 h-4" />
            Super Admin Portal
          </span>
          <h1 className="text-3xl font-black font-rajdhani text-white uppercase tracking-wide">
            STORE MANAGEMENT & ANALYTICS
          </h1>
        </div>
        <div className="text-right">
          <span className="text-xs font-mono text-emerald-400 bg-emerald-950/40 border border-emerald-500/30 px-3 py-1 rounded-full">
            ● Backend Engine Healthy
          </span>
        </div>
      </div>

      {/* KPI Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-[#10121a] p-5 rounded-xl border border-[#232738] space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs font-mono">
            <span>TOTAL REVENUE</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="font-mono font-black text-2xl text-white">₹84,250</div>
          <span className="text-[11px] font-mono text-emerald-400">↑ 18.4% this week</span>
        </div>

        <div className="bg-[#10121a] p-5 rounded-xl border border-[#232738] space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs font-mono">
            <span>SUCCESSFUL ORDERS</span>
            <ShoppingCart className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="font-mono font-black text-2xl text-white">418</div>
          <span className="text-[11px] font-mono text-cyan-400">100% Delivery Success</span>
        </div>

        <div className="bg-[#10121a] p-5 rounded-xl border border-[#232738] space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs font-mono">
            <span>REGISTERED DEVICES</span>
            <Smartphone className="w-4 h-4 text-red-400" />
          </div>
          <div className="font-mono font-black text-2xl text-white">26 Models</div>
          <span className="text-[11px] font-mono text-slate-400">Android & iOS</span>
        </div>

        <div className="bg-[#10121a] p-5 rounded-xl border border-[#232738] space-y-2">
          <div className="flex items-center justify-between text-slate-400 text-xs font-mono">
            <span>ACTIVE PRODUCTS</span>
            <PackageCheck className="w-4 h-4 text-amber-400" />
          </div>
          <div className="font-mono font-black text-2xl text-white">{products.length} Packages</div>
          <span className="text-[11px] font-mono text-amber-400">Basic, Pro & Premium</span>
        </div>
      </div>

      {/* Product Catalog Table */}
      <div className="bg-[#10121a] border border-[#232738] rounded-xl overflow-hidden">
        <div className="p-4 border-b border-[#232738] flex items-center justify-between">
          <h3 className="font-rajdhani font-bold text-lg text-white uppercase">
            Active Sensitivity Catalog
          </h3>
          <span className="text-xs font-mono text-slate-400">
            Database Sync: Active
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-[#08090d] text-slate-400 border-b border-[#232738]">
              <tr>
                <th className="p-3.5">Product Title</th>
                <th className="p-3.5">Tier</th>
                <th className="p-3.5">Price (INR)</th>
                <th className="p-3.5">Price (USD)</th>
                <th className="p-3.5">General</th>
                <th className="p-3.5">Red Dot</th>
                <th className="p-3.5">DPI</th>
                <th className="p-3.5">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#232738]/60 text-slate-300">
              {products.map(p => (
                <tr key={p.id} className="hover:bg-slate-800/30">
                  <td className="p-3.5 font-bold text-white">{p.title}</td>
                  <td className="p-3.5 uppercase text-red-400">{p.tier}</td>
                  <td className="p-3.5">₹{(p.price_inr / 100).toFixed(0)}</td>
                  <td className="p-3.5">${(p.price_usd / 100).toFixed(2)}</td>
                  <td className="p-3.5">{p.sensitivity_config.general}</td>
                  <td className="p-3.5">{p.sensitivity_config.red_dot}</td>
                  <td className="p-3.5 text-cyan-400">{p.sensitivity_config.dpi || 'N/A'}</td>
                  <td className="p-3.5">
                    <span className="bg-emerald-500/10 text-emerald-400 px-2 py-0.5 rounded text-[10px]">
                      PUBLISHED
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
