import React, { useState } from 'react';
import { X, Trash2, ArrowRight, ShieldCheck, Tag, ShoppingBag } from 'lucide-react';
import { useCart } from '../context/CartContext';

interface CartDrawerProps {
  onProceedToCheckout: () => void;
}

export const CartDrawer: React.FC<CartDrawerProps> = ({ onProceedToCheckout }) => {
  const { items, removeFromCart, clearCart, isCartOpen, setIsCartOpen, formatPrice, subtotal, discount, finalTotal, currency } = useCart();
  const [couponInput, setCouponInput] = useState('');
  const [couponApplied, setCouponApplied] = useState(false);

  if (!isCartOpen) return null;

  const handleApplyCoupon = (e: React.FormEvent) => {
    e.preventDefault();
    if (couponInput.toUpperCase() === 'SENSI10') {
      setCouponApplied(true);
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-hidden">
      {/* Backdrop */}
      <div 
        onClick={() => setIsCartOpen(false)}
        className="absolute inset-0 bg-black/80 backdrop-blur-sm transition-opacity" 
      />

      <div className="fixed inset-y-0 right-0 max-w-full flex pl-10">
        <div className="w-screen max-w-md bg-[#0c0e15] border-l border-[#232738] text-white flex flex-col justify-between shadow-2xl">
          {/* Header */}
          <div className="p-5 border-b border-[#232738] flex items-center justify-between">
            <div className="flex items-center gap-2">
              <ShoppingBag className="w-5 h-5 text-red-500" />
              <h2 className="font-rajdhani font-bold text-xl uppercase tracking-wider">Your Sensitivity Cart</h2>
              <span className="text-xs bg-red-600/20 text-red-400 px-2 py-0.5 rounded-full font-mono font-bold">
                {items.length}
              </span>
            </div>
            <button 
              onClick={() => setIsCartOpen(false)}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Cart Item List */}
          <div className="flex-1 overflow-y-auto p-5 space-y-4">
            {items.length === 0 ? (
              <div className="text-center py-16 space-y-3">
                <div className="w-16 h-16 rounded-full bg-[#181b26] border border-[#232738] flex items-center justify-center mx-auto text-slate-500">
                  <ShoppingBag className="w-8 h-8" />
                </div>
                <h3 className="font-rajdhani font-bold text-lg text-slate-300">Your cart is empty</h3>
                <p className="text-xs text-slate-500 max-w-xs mx-auto">
                  Browse our smartphone catalog or run the Device Finder to discover calibrated sensitivity packages.
                </p>
              </div>
            ) : (
              items.map(({ product }) => (
                <div key={product.id} className="p-4 rounded-xl bg-[#12141e] border border-[#232738] flex items-start justify-between gap-3 relative group">
                  <div className="space-y-1 pr-6">
                    <span className="text-[10px] font-mono uppercase font-bold text-red-400 tracking-wider">
                      {product.tier.toUpperCase()} SENSI
                    </span>
                    <h4 className="font-rajdhani font-bold text-base text-white line-clamp-1">
                      {product.title}
                    </h4>
                    <div className="flex items-center gap-3 text-xs font-mono text-slate-400">
                      <span>DPI: {product.sensitivity_config.dpi || 'Standard'}</span>
                      <span>•</span>
                      <span>General: {product.sensitivity_config.general}</span>
                    </div>
                    <div className="font-mono font-bold text-base text-white pt-1">
                      {formatPrice(product.price_inr, product.price_usd)}
                    </div>
                  </div>

                  <button
                    onClick={() => removeFromCart(product.id)}
                    className="p-1.5 rounded text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-colors absolute top-3 right-3"
                    title="Remove item"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))
            )}
          </div>

          {/* Footer & Checkout Area */}
          {items.length > 0 && (
            <div className="p-5 bg-[#08090d] border-t border-[#232738] space-y-4">
              {/* Coupon Form */}
              <form onSubmit={handleApplyCoupon} className="flex gap-2">
                <div className="relative flex-1">
                  <Tag className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                  <input
                    type="text"
                    value={couponInput}
                    onChange={e => setCouponInput(e.target.value)}
                    placeholder="Enter Coupon (e.g. SENSI10)"
                    className="w-full bg-[#12141e] border border-[#232738] rounded-lg pl-9 pr-3 py-2 text-xs font-mono uppercase text-white focus:outline-none focus:border-red-500"
                  />
                </div>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-mono font-bold text-white transition-colors"
                >
                  Apply
                </button>
              </form>

              {couponApplied && (
                <div className="text-xs font-mono text-emerald-400 flex items-center justify-between">
                  <span>Coupon SENSI10 applied!</span>
                  <span>-10%</span>
                </div>
              )}

              {/* Price Breakdown */}
              <div className="space-y-1.5 text-xs font-mono text-slate-400 pt-2 border-t border-[#232738]">
                <div className="flex justify-between">
                  <span>Subtotal</span>
                  <span className="text-white">{currency === 'INR' ? `₹${(subtotal/100).toFixed(0)}` : `$${(subtotal/100).toFixed(2)}`}</span>
                </div>
                {discount > 0 && (
                  <div className="flex justify-between text-emerald-400">
                    <span>Discount (SENSI10)</span>
                    <span>-{currency === 'INR' ? `₹${(discount/100).toFixed(0)}` : `$${(discount/100).toFixed(2)}`}</span>
                  </div>
                )}
                <div className="flex justify-between">
                  <span>Digital Delivery Fee</span>
                  <span className="text-emerald-400 font-bold">FREE (INSTANT)</span>
                </div>
                <div className="flex justify-between text-base font-bold text-white pt-2 border-t border-slate-800">
                  <span>Final Total</span>
                  <span className="text-red-400">{currency === 'INR' ? `₹${(finalTotal/100).toFixed(0)}` : `$${(finalTotal/100).toFixed(2)}`}</span>
                </div>
              </div>

              {/* Instant Delivery Notice */}
              <div className="flex items-center gap-2 text-[11px] text-slate-400 bg-emerald-950/20 border border-emerald-500/20 p-2 rounded-lg">
                <ShieldCheck className="w-4 h-4 text-emerald-400 flex-shrink-0" />
                <span>Instant access in My Orders & encrypted download link after verified payment.</span>
              </div>

              {/* Checkout Button */}
              <button
                onClick={() => {
                  setIsCartOpen(false);
                  onProceedToCheckout();
                }}
                className="btn-esports-primary w-full py-3 text-sm tracking-wider uppercase font-rajdhani"
              >
                <span>Proceed to Checkout</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
