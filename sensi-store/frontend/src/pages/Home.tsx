import React from 'react';
import { Flame, Crosshair, Zap, ShieldCheck, Smartphone, Download, Star, CheckCircle, ArrowRight, HelpCircle } from 'lucide-react';
import { Product } from '../types';
import { ProductCard } from '../components/ProductCard';
import { DeviceFinder } from '../components/DeviceFinder';

interface HomeProps {
  products: Product[];
  onViewProduct: (product: Product) => void;
  onExploreAll: () => void;
  onNavigateDeviceFinder: () => void;
}

export const Home: React.FC<HomeProps> = ({ 
  products, 
  onViewProduct, 
  onExploreAll,
  onNavigateDeviceFinder 
}) => {
  const faqs = [
    {
      q: "Are these sensitivities calibrated for the latest OB46 update?",
      a: "Yes. Every configuration package is tested and updated following each official Free Fire update to adjust for camera engine and drag acceleration modifications."
    },
    {
      q: "Does this involve any illegal software, cheats, or APK modding?",
      a: "Absolutely not. Sensi Store provides legitimate, in-game sensitivity values, device-native DPI settings, and touch calibration guides. We do not distribute or endorse any modified APKs, scripts, or cheats."
    },
    {
      q: "How does the digital delivery work after payment?",
      a: "Delivery is 100% automated. Once your payment is verified via Razorpay (UPI/Cards) or Stripe, your order is instantly marked as PAID and your unique sensitivity package is made available for download in your My Orders dashboard."
    },
    {
      q: "What if my exact phone model is not in the list?",
      a: "You can select your phone's brand and screen refresh rate (60Hz, 90Hz, 120Hz). Our sensitivity guides explain how to calibrate your General and Red Dot values based on your screen aspect ratio."
    }
  ];

  return (
    <div className="space-y-20 pb-12">
      {/* Hero Banner */}
      <section className="relative overflow-hidden pt-12 pb-20 border-b border-[#232738]/60">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] bg-red-600/15 rounded-full blur-[120px] pointer-events-none"></div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
          <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-red-500/10 border border-red-500/30 text-red-400 text-xs font-mono font-bold tracking-widest uppercase mb-6 shadow-glow/30">
            <Flame className="w-4 h-4 animate-bounce" />
            <span>OB46 Competitive Season Calibrated</span>
          </div>

          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black font-rajdhani tracking-tight text-white uppercase max-w-4xl mx-auto leading-none">
            FIND YOUR <span className="text-transparent bg-clip-text bg-gradient-to-r from-red-500 via-red-600 to-orange-500 drop-shadow-[0_0_30px_rgba(239,68,68,0.5)]">PERFECT SENSI</span>
          </h1>

          <p className="mt-5 text-base sm:text-xl text-slate-300 max-w-2xl mx-auto font-inter leading-relaxed">
            Discover sensitivity configurations and DPI settings engineered specifically for your mobile phone and screen refresh rate.
          </p>

          <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
            <button
              onClick={onExploreAll}
              className="btn-esports-primary w-full sm:w-auto text-base px-8 py-3.5 font-rajdhani uppercase tracking-wider"
            >
              <Zap className="w-5 h-5" />
              <span>Explore All Sensi</span>
            </button>
            <button
              onClick={onNavigateDeviceFinder}
              className="btn-esports-outline w-full sm:w-auto text-base px-8 py-3.5 font-rajdhani uppercase tracking-wider"
            >
              <Crosshair className="w-5 h-5 text-red-500" />
              <span>Find My Device</span>
            </button>
          </div>

          {/* Quick Metrics */}
          <div className="mt-16 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto text-left">
            <div className="bg-[#10121a] p-4 rounded-xl border border-[#232738]">
              <span className="block text-2xl font-black font-orbitron text-red-500">26+</span>
              <span className="text-xs text-slate-400 font-inter">Tested Smartphone Models</span>
            </div>
            <div className="bg-[#10121a] p-4 rounded-xl border border-[#232738]">
              <span className="block text-2xl font-black font-orbitron text-white">100%</span>
              <span className="text-xs text-slate-400 font-inter">Instant Digital Delivery</span>
            </div>
            <div className="bg-[#10121a] p-4 rounded-xl border border-[#232738]">
              <span className="block text-2xl font-black font-orbitron text-cyan-400">120Hz+</span>
              <span className="text-xs text-slate-400 font-inter">High Refresh Optimization</span>
            </div>
            <div className="bg-[#10121a] p-4 rounded-xl border border-[#232738]">
              <span className="block text-2xl font-black font-orbitron text-emerald-400">4.9/5</span>
              <span className="text-xs text-slate-400 font-inter">Verified Player Rating</span>
            </div>
          </div>
        </div>
      </section>

      {/* Interactive Device Finder Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <DeviceFinder onSearchComplete={onExploreAll} />
      </section>

      {/* Featured Sensitivities Grid */}
      <section id="featured" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-4">
          <div>
            <div className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest mb-1">
              Top Ranked Packages
            </div>
            <h2 className="text-3xl font-black font-rajdhani text-white uppercase tracking-wide">
              FEATURED SENSITIVITY PRESETS
            </h2>
          </div>
          <button
            onClick={onExploreAll}
            className="text-sm font-semibold font-rajdhani text-red-400 hover:text-red-300 flex items-center gap-1.5 transition-colors"
          >
            <span>View All Packages</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {products.slice(0, 3).map(product => (
            <ProductCard
              key={product.id}
              product={product}
              onViewDetails={onViewProduct}
            />
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-[#10121a] border border-[#232738] rounded-2xl p-8 sm:p-12 relative overflow-hidden">
          <div className="text-center max-w-xl mx-auto mb-10">
            <span className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest">
              Simple 3-Step Process
            </span>
            <h2 className="text-3xl font-black font-rajdhani text-white uppercase mt-1">
              HOW SENSI STORE WORKS
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="space-y-3 p-6 rounded-xl bg-[#08090d] border border-[#232738] relative">
              <span className="font-orbitron font-black text-4xl text-red-600/30 absolute top-4 right-4">01</span>
              <div className="w-10 h-10 rounded-lg bg-red-600/10 border border-red-500/30 flex items-center justify-center text-red-400">
                <Smartphone className="w-5 h-5" />
              </div>
              <h3 className="font-rajdhani font-bold text-xl text-white">Select Your Device</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Choose your exact phone model (iPhone, Samsung, OnePlus, POCO, ROG) to view benchmarked sensitivity settings.
              </p>
            </div>

            <div className="space-y-3 p-6 rounded-xl bg-[#08090d] border border-[#232738] relative">
              <span className="font-orbitron font-black text-4xl text-red-600/30 absolute top-4 right-4">02</span>
              <div className="w-10 h-10 rounded-lg bg-red-600/10 border border-red-500/30 flex items-center justify-center text-red-400">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <h3 className="font-rajdhani font-bold text-xl text-white">Secure Checkout</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Pay safely in INR (UPI, Cards) or USD (Cards, Stripe). Payment verification runs on backend webhooks.
              </p>
            </div>

            <div className="space-y-3 p-6 rounded-xl bg-[#08090d] border border-[#232738] relative">
              <span className="font-orbitron font-black text-4xl text-red-600/30 absolute top-4 right-4">03</span>
              <div className="w-10 h-10 rounded-lg bg-red-600/10 border border-red-500/30 flex items-center justify-center text-red-400">
                <Download className="w-5 h-5" />
              </div>
              <h3 className="font-rajdhani font-bold text-xl text-white">Instant Digital Access</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Receive instant access to your calibrated sensitivity values, DPI guide, and setup instructions in My Orders.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Verified Player Reviews */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-xl mx-auto mb-10">
          <span className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest">
            Community Feedback
          </span>
          <h2 className="text-3xl font-black font-rajdhani text-white uppercase mt-1">
            VERIFIED GAMER REVIEWS
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-[#10121a] p-6 rounded-xl border border-[#232738] space-y-3">
            <div className="flex items-center gap-1 text-amber-400">
              {[...Array(5)].map((_, i) => <Star key={i} className="w-4 h-4 fill-amber-400" />)}
            </div>
            <p className="text-xs text-slate-300 leading-relaxed italic">
              "The iPhone 15 Pro pack fixed my scope jitter completely. The 42% button size recommendation made close-range drag shots so much more consistent."
            </p>
            <div className="pt-3 border-t border-slate-800 flex items-center justify-between text-xs">
              <span className="font-bold text-white">Rohan K.</span>
              <span className="font-mono text-slate-500">iPhone 15 Pro</span>
            </div>
          </div>

          <div className="bg-[#10121a] p-6 rounded-xl border border-[#232738] space-y-3">
            <div className="flex items-center gap-1 text-amber-400">
              {[...Array(5)].map((_, i) => <Star key={i} className="w-4 h-4 fill-amber-400" />)}
            </div>
            <p className="text-xs text-slate-300 leading-relaxed italic">
              "Galaxy S24 Ultra Sensi is worth every rupee. The 440 DPI + 96 General sensitivity feels buttery smooth on 120Hz."
            </p>
            <div className="pt-3 border-t border-slate-800 flex items-center justify-between text-xs">
              <span className="font-bold text-white">Devansh M.</span>
              <span className="font-mono text-slate-500">Galaxy S24 Ultra</span>
            </div>
          </div>

          <div className="bg-[#10121a] p-6 rounded-xl border border-[#232738] space-y-3">
            <div className="flex items-center gap-1 text-amber-400">
              {[...Array(5)].map((_, i) => <Star key={i} className="w-4 h-4 fill-amber-400" />)}
            </div>
            <p className="text-xs text-slate-300 leading-relaxed italic">
              "Bought the POCO X6 Pro guide. Clean explanation of Red Dot and 2X scope values. Instant download right after UPI payment."
            </p>
            <div className="pt-3 border-t border-slate-800 flex items-center justify-between text-xs">
              <span className="font-bold text-white">Aakash S.</span>
              <span className="font-mono text-slate-500">POCO X6 Pro</span>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-8">
          <span className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest">
            Common Questions
          </span>
          <h2 className="text-3xl font-black font-rajdhani text-white uppercase mt-1">
            FREQUENTLY ASKED QUESTIONS
          </h2>
        </div>

        <div className="space-y-3">
          {faqs.map((faq, idx) => (
            <div key={idx} className="bg-[#10121a] border border-[#232738] rounded-xl p-5 space-y-2">
              <h3 className="font-rajdhani font-bold text-lg text-white flex items-center gap-2">
                <HelpCircle className="w-4 h-4 text-red-500" />
                {faq.q}
              </h3>
              <p className="text-xs text-slate-400 leading-relaxed pl-6">
                {faq.a}
              </p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
