import React from 'react';
import { Flame, ShieldCheck, Zap, DownloadCloud, Heart } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-[#08090d] border-t border-[#232738] text-slate-400 pt-12 pb-24 md:pb-12 px-4 sm:px-6 lg:px-8 mt-20">
      <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-8 mb-12">
        {/* Brand Col */}
        <div className="space-y-4 md:col-span-1">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded bg-red-600 flex items-center justify-center text-white shadow-glow">
              <Flame className="w-5 h-5" />
            </div>
            <span className="font-orbitron font-bold text-lg text-white tracking-wider">
              SENSI<span className="text-red-500">STORE</span>
            </span>
          </div>
          <p className="text-sm text-slate-400 leading-relaxed">
            The premier digital marketplace for device-calibrated Free Fire sensitivity presets and drag-headshot configurations.
          </p>
          <div className="flex items-center gap-2 text-xs text-emerald-400">
            <ShieldCheck className="w-4 h-4" />
            <span>100% Verified Digital Delivery</span>
          </div>
        </div>

        {/* Quick Links */}
        <div>
          <h4 className="font-rajdhani font-bold text-white text-base uppercase tracking-wider mb-3">
            Sensitivity Marketplace
          </h4>
          <ul className="space-y-2 text-sm">
            <li><a href="#featured" className="hover:text-red-400 transition-colors">iPhone Pro Configurations</a></li>
            <li><a href="#featured" className="hover:text-red-400 transition-colors">Samsung Galaxy Ultra Pack</a></li>
            <li><a href="#featured" className="hover:text-red-400 transition-colors">OnePlus 120Hz HyperBoost</a></li>
            <li><a href="#featured" className="hover:text-red-400 transition-colors">POCO & Xiaomi Speed Sensi</a></li>
            <li><a href="#featured" className="hover:text-red-400 transition-colors">ASUS ROG & iQOO Tournament</a></li>
          </ul>
        </div>

        {/* Support & Policies */}
        <div>
          <h4 className="font-rajdhani font-bold text-white text-base uppercase tracking-wider mb-3">
            Customer Support & Policies
          </h4>
          <ul className="space-y-2 text-sm">
            <li><span className="hover:text-red-400 cursor-pointer">Instant Download FAQ</span></li>
            <li><span className="hover:text-red-400 cursor-pointer">Refund & Cancellation Policy</span></li>
            <li><span className="hover:text-red-400 cursor-pointer">Digital Delivery Terms</span></li>
            <li><span className="hover:text-red-400 cursor-pointer">Privacy Policy</span></li>
            <li><span className="hover:text-red-400 cursor-pointer">Payment Gateway Verification</span></li>
          </ul>
        </div>

        {/* Guarantee Badge */}
        <div className="bg-[#10121a] p-4 rounded-xl border border-[#232738] space-y-3">
          <div className="flex items-center gap-2 text-red-400 font-bold font-rajdhani text-sm uppercase">
            <Zap className="w-4 h-4" />
            <span>Automatic Delivery Engine</span>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            All sensitivity packages are digitally watermarked and delivered instantaneously upon verified payment via UPI or Cards.
          </p>
          <div className="pt-2 border-t border-slate-800 text-[11px] font-mono text-slate-500">
            Version 1.0 (OB46 Season Tested)
          </div>
        </div>
      </div>

      {/* Mandatory Disclaimer */}
      <div className="max-w-7xl mx-auto pt-8 border-t border-[#232738]/80 text-center space-y-2 text-xs text-slate-500">
        <p className="max-w-3xl mx-auto leading-relaxed">
          <strong className="text-slate-400">Legal Disclaimer:</strong> Sensi Store is an independent third-party digital marketplace and is not officially affiliated with, endorsed by, or sponsored by Garena or Free Fire. All sensitivity values, DPI benchmarks, and guides are user-experience calibrations and do not modify game code or distribute modified APKs.
        </p>
        <p className="text-slate-600">
          © {new Date().getFullYear()} Sensi Store. All rights reserved. Built with precision for competitive mobile gamers.
        </p>
      </div>
    </footer>
  );
};
