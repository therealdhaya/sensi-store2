import React from 'react';
import { Star, ShieldCheck, ShoppingCart, Eye, Sparkles } from 'lucide-react';
import { Product } from '../types';
import { useCart } from '../context/CartContext';

interface ProductCardProps {
  product: Product;
  onViewDetails: (product: Product) => void;
}

export const ProductCard: React.FC<ProductCardProps> = ({ product, onViewDetails }) => {
  const { addToCart, formatPrice } = useCart();

  const getTierBadge = (tier: string) => {
    switch (tier.toLowerCase()) {
      case 'premium':
        return <span className="badge-tier-premium"><Sparkles className="w-3 h-3" /> Premium</span>;
      case 'pro':
        return <span className="badge-tier-pro"><ShieldCheck className="w-3 h-3" /> Pro Sensi</span>;
      default:
        return <span className="badge-tier-basic">Basic Sensi</span>;
    }
  };

  return (
    <div className="card-esports flex flex-col justify-between overflow-hidden group">
      <div>
        {/* Card Header & Badges */}
        <div className="p-4 bg-gradient-to-b from-[#181b26] to-[#10121a] border-b border-[#232738] relative">
          <div className="flex items-center justify-between gap-2 mb-2">
            {getTierBadge(product.tier)}
            <div className="flex items-center gap-1 text-xs font-mono text-amber-400 font-bold bg-amber-500/10 px-2 py-0.5 rounded border border-amber-500/20">
              <Star className="w-3 h-3 fill-amber-400" />
              <span>{product.rating}</span>
              <span className="text-slate-500 font-normal">({product.review_count})</span>
            </div>
          </div>

          <h3 
            onClick={() => onViewDetails(product)}
            className="font-rajdhani font-bold text-lg text-white group-hover:text-red-400 transition-colors cursor-pointer line-clamp-1"
          >
            {product.title}
          </h3>

          <p className="text-xs text-slate-400 line-clamp-2 mt-1 min-h-[32px]">
            {product.description}
          </p>
        </div>

        {/* Sensitivity Spec Matrix */}
        <div className="p-4 space-y-3">
          <div className="grid grid-cols-3 gap-2 text-center">
            <div className="bg-[#08090d] p-2 rounded-lg border border-[#232738]">
              <span className="block text-[10px] uppercase font-mono text-slate-400">General</span>
              <span className="font-mono font-bold text-base text-red-400">{product.sensitivity_config.general}</span>
            </div>
            <div className="bg-[#08090d] p-2 rounded-lg border border-[#232738]">
              <span className="block text-[10px] uppercase font-mono text-slate-400">Red Dot</span>
              <span className="font-mono font-bold text-base text-white">{product.sensitivity_config.red_dot}</span>
            </div>
            <div className="bg-[#08090d] p-2 rounded-lg border border-[#232738]">
              <span className="block text-[10px] uppercase font-mono text-slate-400">DPI</span>
              <span className="font-mono font-bold text-base text-cyan-400">
                {product.sensitivity_config.dpi > 0 ? product.sensitivity_config.dpi : 'Default'}
              </span>
            </div>
          </div>

          {/* Supported Device Chips */}
          {product.supported_devices && product.supported_devices.length > 0 && (
            <div className="pt-2 border-t border-slate-800/80">
              <span className="block text-[10px] font-mono uppercase text-slate-500 mb-1">
                Verified Devices:
              </span>
              <div className="flex flex-wrap gap-1">
                {product.supported_devices.slice(0, 2).map((dev, idx) => (
                  <span key={idx} className="bg-slate-800/80 text-slate-300 text-[11px] px-2 py-0.5 rounded font-mono">
                    {dev}
                  </span>
                ))}
                {product.supported_devices.length > 2 && (
                  <span className="text-[11px] text-red-400 font-mono self-center">
                    +{product.supported_devices.length - 2} more
                  </span>
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Card Footer: Price & Action */}
      <div className="p-4 pt-3 bg-[#0c0e15] border-t border-[#232738] flex items-center justify-between gap-3">
        <div>
          <div className="font-mono font-black text-xl text-white">
            {formatPrice(product.price_inr, product.price_usd)}
          </div>
          {product.original_price_inr && (
            <span className="text-xs font-mono line-through text-slate-500">
              {formatPrice(product.original_price_inr, product.price_usd * 2)}
            </span>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onViewDetails(product)}
            className="p-2 rounded-lg border border-slate-700 hover:border-slate-500 text-slate-300 hover:text-white transition-colors"
            title="View Sensitivity Specs"
          >
            <Eye className="w-4 h-4" />
          </button>
          <button
            onClick={() => addToCart(product)}
            className="btn-esports-primary text-xs py-2 px-3"
          >
            <ShoppingCart className="w-3.5 h-3.5" />
            Buy Now
          </button>
        </div>
      </div>
    </div>
  );
};
