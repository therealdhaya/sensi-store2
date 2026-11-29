import React from 'react';
import { ArrowLeft, Star, ShieldCheck, CheckCircle2, Smartphone, Download, ShoppingCart, Info, Sparkles } from 'lucide-react';
import { Product } from '../types';
import { useCart } from '../context/CartContext';

interface ProductDetailProps {
  product: Product;
  onBack: () => void;
  onProceedToCheckout: () => void;
}

export const ProductDetail: React.FC<ProductDetailProps> = ({ product, onBack, onProceedToCheckout }) => {
  const { addToCart, formatPrice } = useCart();
  const cfg = product.sensitivity_config;

  const handleInstantBuy = () => {
    addToCart(product);
    onProceedToCheckout();
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Back button */}
      <button
        onClick={onBack}
        className="inline-flex items-center gap-2 text-xs font-mono text-slate-400 hover:text-white transition-colors"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Back to Catalog</span>
      </button>

      {/* Hero Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Column: Product Info & Sensitivity Matrix */}
        <div className="lg:col-span-2 space-y-8">
          <div className="bg-[#10121a] border border-[#232738] rounded-2xl p-6 sm:p-8 space-y-6">
            <div className="flex flex-wrap items-center gap-3">
              <span className="badge-tier-premium uppercase tracking-widest text-xs">
                {product.tier} PACKAGE
              </span>
              <span className="text-xs font-mono text-emerald-400 bg-emerald-950/40 border border-emerald-500/30 px-2.5 py-0.5 rounded-full flex items-center gap-1">
                <CheckCircle2 className="w-3.5 h-3.5" />
                OB46 Tested & Verified
              </span>
              <div className="flex items-center gap-1 text-xs font-mono text-amber-400 font-bold bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">
                <Star className="w-3.5 h-3.5 fill-amber-400" />
                <span>{product.rating}</span>
                <span className="text-slate-500 font-normal">({product.review_count} reviews)</span>
              </div>
            </div>

            <h1 className="text-3xl sm:text-4xl font-black font-rajdhani text-white uppercase tracking-wide">
              {product.title}
            </h1>

            <p className="text-slate-300 text-sm leading-relaxed">
              {product.description}
            </p>

            {/* In-Game Sensitivity Value Grid */}
            <div className="space-y-3 pt-4 border-t border-[#232738]">
              <h3 className="font-rajdhani font-bold text-lg text-white uppercase flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-red-500" />
                Calibrated Sensitivity Values
              </h3>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div className="bg-[#08090d] p-3 rounded-xl border border-red-500/30">
                  <span className="block text-[11px] font-mono uppercase text-slate-400">General</span>
                  <span className="font-mono font-bold text-2xl text-red-400">{cfg.general}</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-xl border border-[#232738]">
                  <span className="block text-[11px] font-mono uppercase text-slate-400">Red Dot</span>
                  <span className="font-mono font-bold text-2xl text-white">{cfg.red_dot}</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-xl border border-[#232738]">
                  <span className="block text-[11px] font-mono uppercase text-slate-400">2X Scope</span>
                  <span className="font-mono font-bold text-2xl text-white">{cfg.scope_2x}</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-xl border border-[#232738]">
                  <span className="block text-[11px] font-mono uppercase text-slate-400">4X Scope</span>
                  <span className="font-mono font-bold text-2xl text-white">{cfg.scope_4x}</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-xl border border-[#232738]">
                  <span className="block text-[11px] font-mono uppercase text-slate-400">Sniper Scope</span>
                  <span className="font-mono font-bold text-2xl text-white">{cfg.sniper_scope}</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-xl border border-[#232738]">
                  <span className="block text-[11px] font-mono uppercase text-slate-400">Free Look</span>
                  <span className="font-mono font-bold text-2xl text-white">{cfg.free_look}</span>
                </div>
              </div>
            </div>

            {/* Hardware & Touch Settings */}
            <div className="space-y-3 pt-4 border-t border-[#232738]">
              <h3 className="font-rajdhani font-bold text-lg text-white uppercase flex items-center gap-2">
                <Smartphone className="w-4 h-4 text-cyan-400" />
                Touch & Display Optimization
              </h3>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                <div className="bg-[#08090d] p-3 rounded-lg border border-[#232738]">
                  <span className="text-slate-500 block">Screen DPI</span>
                  <span className="text-cyan-400 font-bold text-base">{cfg.dpi > 0 ? cfg.dpi : 'Default iOS'}</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-lg border border-[#232738]">
                  <span className="text-slate-500 block">Fire Button</span>
                  <span className="text-white font-bold text-base">{cfg.fire_button_size}% Size</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-lg border border-[#232738]">
                  <span className="text-slate-500 block">Graphics</span>
                  <span className="text-white font-bold text-base">{cfg.recommended_graphics}</span>
                </div>
                <div className="bg-[#08090d] p-3 rounded-lg border border-[#232738]">
                  <span className="text-slate-500 block">High FPS</span>
                  <span className="text-emerald-400 font-bold text-base">{cfg.high_fps}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Setup Instructions */}
          <div className="bg-[#10121a] border border-[#232738] rounded-2xl p-6 sm:p-8 space-y-4">
            <h3 className="font-rajdhani font-bold text-xl text-white uppercase">
              Installation & Calibration Guide
            </h3>
            <ol className="list-decimal list-inside space-y-2 text-xs text-slate-300 leading-relaxed font-inter">
              <li>Open Free Fire Settings &gt; Sensitivity. Input the exact numbers listed above.</li>
              <li>Go to Controls &gt; Custom HUD. Adjust your Right Fire Button to the specified percentage.</li>
              <li>(For Android) In Developer Options, set your Smallest Width (DPI) to the recommended value.</li>
              <li>Restart Free Fire and test drag-shot recovery in the Training Ground.</li>
            </ol>
          </div>
        </div>

        {/* Right Column: Sticky Purchase Box */}
        <div className="space-y-6">
          <div className="bg-[#10121a] border border-red-500/40 rounded-2xl p-6 shadow-glow/20 space-y-6 sticky top-24">
            <div className="space-y-1">
              <span className="text-xs font-mono uppercase text-slate-400">Total Purchase Price</span>
              <div className="flex items-baseline gap-3">
                <span className="font-mono font-black text-3xl text-white">
                  {formatPrice(product.price_inr, product.price_usd)}
                </span>
                {product.original_price_inr && (
                  <span className="text-sm font-mono line-through text-slate-500">
                    {formatPrice(product.original_price_inr, product.price_usd * 2)}
                  </span>
                )}
              </div>
              <span className="text-[11px] font-mono text-emerald-400 block pt-1">
                ✓ 50% Off OB46 Seasonal Launch Price
              </span>
            </div>

            <div className="space-y-3">
              <button
                onClick={handleInstantBuy}
                className="btn-esports-primary w-full py-3.5 text-base font-rajdhani uppercase tracking-wider"
              >
                Instant Checkout
              </button>
              <button
                onClick={() => addToCart(product)}
                className="btn-esports-outline w-full py-3 text-sm font-rajdhani uppercase tracking-wider"
              >
                <ShoppingCart className="w-4 h-4" />
                Add to Cart
              </button>
            </div>

            {/* Deliverables List */}
            <div className="space-y-2.5 pt-4 border-t border-[#232738] text-xs text-slate-300">
              <span className="font-mono font-bold text-slate-400 uppercase text-[11px] block">
                What's Included:
              </span>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-red-500 flex-shrink-0" />
                <span>Complete In-Game Sensitivity Configuration</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-red-500 flex-shrink-0" />
                <span>Tested Custom HUD Fire Button Size & Position</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-red-500 flex-shrink-0" />
                <span>Device DPI & Pointer Speed Benchmark</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-red-500 flex-shrink-0" />
                <span>Instant PDF & TXT Guide Download in My Orders</span>
              </div>
            </div>

            {/* Security Guarantee */}
            <div className="p-3 rounded-xl bg-[#08090d] border border-[#232738] text-[11px] text-slate-400 space-y-1">
              <div className="flex items-center gap-1.5 text-emerald-400 font-bold">
                <ShieldCheck className="w-4 h-4" />
                <span>Automated Delivery Guarantee</span>
              </div>
              <p>Your access token is generated securely upon verified payment. Digital files are permanently accessible in your account.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
