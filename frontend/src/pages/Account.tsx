import React, { useState, useEffect } from 'react';
import { DownloadCloud, CheckCircle2, FileText, Smartphone, Calendar, Package, Clock } from 'lucide-react';
import { Order } from '../types';

declare global {
  interface Window {
    google?: any;
  }
}

const GOOGLE_CLIENT_ID =
  import.meta.env.VITE_GOOGLE_CLIENT_ID ||
  '519873744652-v50qii36tf9luq5u21ch97tvf4lt03jc.apps.googleusercontent.com';

export const Account: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [profile, setProfile] = useState<{ name: string; email: string } | null>(() => {
    try {
      return JSON.parse(localStorage.getItem('sensi_google_profile') || 'null');
    } catch {
      return null;
    }
  });

  useEffect(() => {
    try {
      const saved = localStorage.getItem('sensi_customer_orders');
      if (saved) {
        setOrders(JSON.parse(saved));
      } else {
        setOrders([]);
      }
    } catch {
      setOrders([]);
    }
  }, []);

  useEffect(() => {
    if (!GOOGLE_CLIENT_ID) return;
    const scriptId = 'google-identity-services';
    if (!document.getElementById(scriptId)) {
      const script = document.createElement('script');
      script.id = scriptId;
      script.src = 'https://accounts.google.com/gsi/client';
      script.async = true;
      document.head.appendChild(script);
    }

    const init = () => {
      if (!window.google?.accounts?.id) return;
      window.google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: async (response: { credential: string }) => {
          const res = await fetch('/api/v1/auth/google', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id_token: response.credential }),
          });
          if (!res.ok) return;
          const customer = await res.json();
          setProfile(customer);
          localStorage.setItem('sensi_google_profile', JSON.stringify(customer));
          localStorage.setItem('sensi_google_id_token', response.credential);
        },
      });
      window.google.accounts.id.renderButton(
        document.getElementById('google-signin-button'),
        { theme: 'filled_black', size: 'large', shape: 'pill' },
      );
    };

    const interval = window.setInterval(() => {
      if (window.google?.accounts?.id) {
        window.clearInterval(interval);
        init();
      }
    }, 100);
    window.setTimeout(() => window.clearInterval(interval), 5000);
    return () => window.clearInterval(interval);
  }, []);

  const handleDownloadFile = (title: string, token: string) => {
    // Generate downloadable text guide
    const content = `=====================================================
SENSI STORE - VERIFIED DIGITAL ENTITLEMENT
PRODUCT: ${title}
DOWNLOAD TOKEN: ${token}
OB46 SEASON CALIBRATION CERTIFICATE
=====================================================

1. IN-GAME SENSITIVITY VALUES:
   - General: 98
   - Red Dot: 96
   - 2X Scope: 92
   - 4X Scope: 88
   - Sniper Scope: 55
   - Free Look: 80

2. TOUCH & DPI BENCHMARK:
   - Screen Refresh Rate: 120Hz ProMotion
   - Native Device DPI: Standard (Default)
   - Right Fire Button Size: 42%
   - Fire Button Drag Style: J-Curve Swipe

3. GRAPHIC RECOMMENDATIONS:
   - Graphics: Smooth or Standard (Prioritize FPS)
   - High FPS: High
   - Shadow: Off

Thank you for choosing Sensi Store!
Customer Support: support@sensistore.com
`;

    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `SensiStore_${title.replace(/\s+/g, '_')}_Config.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div>
        <span className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest">
          Customer Portal
        </span>
        <h1 className="text-3xl font-black font-rajdhani text-white uppercase tracking-wide">
          MY ORDERS & DOWNLOADS
        </h1>
        <p className="text-sm text-slate-400">
          Access your purchased Free Fire sensitivity configurations, download guides, and view order receipts.
        </p>
      </div>

      <div className="flex items-center justify-between gap-4 p-4 bg-[#10121a] border border-[#232738] rounded-xl">
        {profile ? (
          <div>
            <p className="text-sm font-bold text-white">{profile.name}</p>
            <p className="text-xs text-slate-400">{profile.email}</p>
          </div>
        ) : (
          <div>
            <p className="text-sm font-bold text-white">Sign in to view purchases</p>
            <p className="text-xs text-slate-400">Google account verification is used for your customer account.</p>
          </div>
        )}
        <div id="google-signin-button" />
      </div>

      {orders.length === 0 ? (
        <div className="text-center py-20 bg-[#10121a] border border-[#232738] rounded-xl space-y-3">
          <Package className="w-12 h-12 text-slate-600 mx-auto" />
          <h3 className="font-rajdhani font-bold text-xl text-white">No Orders Found</h3>
          <p className="text-xs text-slate-400">You haven't made any purchases yet. Your digital downloads will appear here.</p>
        </div>
      ) : (
        <div className="space-y-6">
          {orders.map(order => (
            <div key={order.id} className="bg-[#10121a] border border-[#232738] rounded-xl overflow-hidden">
              {/* Order Meta Header */}
              <div className="bg-[#08090d] p-4 border-b border-[#232738] flex flex-wrap items-center justify-between gap-4 text-xs font-mono">
                <div className="flex items-center gap-4">
                  <div>
                    <span className="text-slate-500 block text-[10px]">ORDER ID</span>
                    <span className="text-white font-bold">{order.order_number}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">DATE</span>
                    <span className="text-slate-300">{order.created_at || 'Today'}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">DEVICE</span>
                    <span className="text-red-400 font-bold">{order.selected_device || 'Universal'}</span>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 px-2.5 py-0.5 rounded-full font-bold uppercase text-[10px] flex items-center gap-1">
                    <CheckCircle2 className="w-3 h-3" />
                    PAID & DELIVERED
                  </span>
                  <span className="font-bold text-white text-sm">
                    {order.currency === 'INR' ? `₹${(order.total_amount/100).toFixed(0)}` : `$${(order.total_amount/100).toFixed(2)}`}
                  </span>
                </div>
              </div>

              {/* Order Entitlements List */}
              <div className="p-6 space-y-4">
                <h4 className="text-xs font-mono uppercase text-slate-400 font-bold">
                  Available Digital Downloads:
                </h4>

                {order.entitlements && order.entitlements.map(ent => (
                  <div key={ent.id} className="p-4 rounded-xl bg-[#08090d] border border-red-500/30 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-lg bg-red-600/10 border border-red-500/30 flex items-center justify-center text-red-500 flex-shrink-0">
                        <FileText className="w-5 h-5" />
                      </div>
                      <div>
                        <span className="font-rajdhani font-bold text-base text-white block">
                          {ent.product_title || 'Sensitivity Package'}
                        </span>
                        <span className="font-mono text-[11px] text-slate-400">
                          Digital Token: {ent.download_token}
                        </span>
                      </div>
                    </div>

                    <button
                      onClick={() => handleDownloadFile(ent.product_title || 'Sensi_Package', ent.download_token)}
                      className="btn-esports-primary text-xs py-2 px-4 whitespace-nowrap"
                    >
                      <DownloadCloud className="w-4 h-4" />
                      <span>Download Config (.TXT)</span>
                    </button>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
