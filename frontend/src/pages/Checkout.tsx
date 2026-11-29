import React, { useState, useEffect, useRef } from 'react';
import { ShieldCheck, Lock, ExternalLink, RefreshCw } from 'lucide-react';
import { useCart } from '../context/CartContext';
import { Order } from '../types';

declare global {
  interface Window {
    WhopElements?: () => WhopElementsApi;
  }
}

interface WhopElementsApi {
  checkout: {
    create: (options: {
      plan: string;
      metadata: Record<string, string>;
      returnUrl: string;
      onLoadingChange?: (loading: boolean) => void;
      onError?: (error: { message: string }) => void;
    }) => WhopCheckoutHandle;
  };
}

interface WhopCheckoutHandle {
  create: (type: 'checkout') => {
    mount: (target: HTMLElement) => void;
  };
  destroy: () => void;
}

// The server selects the Whop plan and enforces the product price.
export const WHOP_BIZ_ACCOUNT_ID = "biz_VGWhzRgrcA4avW";

interface CheckoutProps {
  onOrderSuccess: (order: Order) => void;
  onCancel: () => void;
}

export const Checkout: React.FC<CheckoutProps> = ({ onOrderSuccess, onCancel }) => {
  const { items, subtotal, discount, finalTotal, formatPrice } = useCart();
  const [email, setEmail] = useState('gamer@sensistore.com');
  const [name, setName] = useState('Raistar Player');
  const [phoneModel, setPhoneModel] = useState('Galaxy S24 Ultra / iPhone 15 Pro');
  const [orderId, setOrderId] = useState<string>('');
  const [planId, setPlanId] = useState<string>('');
  const [isLoadingSdk, setIsLoadingSdk] = useState(true);
  const [mountError, setMountError] = useState<string | null>(null);
  const checkoutContainerRef = useRef<HTMLDivElement>(null);
  const checkoutHandleRef = useRef<WhopCheckoutHandle | null>(null);

  // Initialize order on server and mount Whop Embedded Checkout
  useEffect(() => {
    let isMounted = true;

    async function initCheckout() {
      setIsLoadingSdk(true);
      setMountError(null);
      checkoutHandleRef.current?.destroy();
      checkoutHandleRef.current = null;

      try {
        // 1. Create pending order on server to obtain order_id for metadata
        const res = await fetch('/api/v1/orders/initiate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email,
            name,
            device: phoneModel,
          })
        });

        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || 'Could not create your order.');
        }
        if (!data.order_id || !data.plan_id) {
          throw new Error('Checkout is not fully configured for this product.');
        }
        const generatedOrderId = data.order_id;
        const configuredPlanId = data.plan_id;

        if (!isMounted) return;
        setOrderId(generatedOrderId);
        setPlanId(configuredPlanId);

        // 2. Ensure Whop Elements SDK script is loaded
        if (!window.WhopElements) {
          const scriptId = 'whop-elements-sdk-script';
          if (!document.getElementById(scriptId)) {
            const script = document.createElement('script');
            script.id = scriptId;
            script.src = 'https://cdn.whop.com/elements/amber/elements.js';
            script.setAttribute('data-whop-elements', '');
            script.async = true;
            document.head.appendChild(script);
            await new Promise(resolve => {
              script.onload = resolve;
              script.onerror = resolve;
            });
          }
        }

        // Wait brief tick for window.WhopElements initialization
        let attempts = 0;
        while (!window.WhopElements && attempts < 20) {
          await new Promise(r => setTimeout(r, 100));
          attempts++;
        }

        if (!window.WhopElements) {
          throw new Error('Whop Elements SDK failed to initialize from CDN');
        }

        if (!isMounted || !checkoutContainerRef.current) return;
        checkoutContainerRef.current.innerHTML = '';

        // 3. Mount Whop Checkout Element
        // The server selects the plan; its configured price is authoritative.
        const returnUrl = `${window.location.origin}/checkout/return?order_id=${encodeURIComponent(generatedOrderId)}`;
        const whop = window.WhopElements();
        const checkoutHandle = whop.checkout.create({
          plan: configuredPlanId,
          metadata: {
            order_id: generatedOrderId,
            account_id: WHOP_BIZ_ACCOUNT_ID
          },
          returnUrl,
          onLoadingChange: loading => {
            if (isMounted) setIsLoadingSdk(loading);
          },
          onError: error => {
            if (isMounted) {
              setMountError(error.message || 'Whop Checkout could not be loaded.');
              setIsLoadingSdk(false);
            }
          },
        });

        checkoutHandleRef.current = checkoutHandle;
        checkoutHandle.create('checkout').mount(checkoutContainerRef.current);
        setIsLoadingSdk(false);
      } catch (err: unknown) {
        if (isMounted) {
          console.error('[Whop React Checkout]', err);
          setMountError(err instanceof Error ? err.message : 'Failed to initialize Whop Checkout');
          setIsLoadingSdk(false);
        }
      }
    }

    initCheckout();

    return () => {
      isMounted = false;
      checkoutHandleRef.current?.destroy();
      checkoutHandleRef.current = null;
    };
  }, [email, phoneModel]);

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div>
        <span className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest">
          Whop Payments • Official Integration
        </span>
        <h1 className="text-3xl font-black font-rajdhani text-white uppercase tracking-wide">
          SECURE DIGITAL CHECKOUT
        </h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Column: Customer details & Order summary */}
        <div className="lg:col-span-5 space-y-6">
          <div className="bg-[#10121a] border border-[#232738] rounded-xl p-6 space-y-4">
            <h3 className="font-rajdhani font-bold text-lg text-white uppercase flex items-center gap-2">
              <span className="w-6 h-6 rounded-full bg-red-600 text-white font-mono text-xs flex items-center justify-center">1</span>
              Customer Information
            </h3>

            <div className="space-y-3">
              <div>
                <label className="block text-xs font-mono text-slate-300 uppercase mb-1">
                  Email (Digital Delivery) *
                </label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  placeholder="gamer@example.com"
                  className="w-full bg-[#08090d] border border-[#232738] rounded-lg px-3 py-2.5 text-sm text-white focus:outline-none focus:border-red-500 font-inter"
                />
              </div>

              <div>
                <label className="block text-xs font-mono text-slate-300 uppercase mb-1">
                  Gamer / In-Game Name
                </label>
                <input
                  type="text"
                  value={name}
                  onChange={e => setName(e.target.value)}
                  placeholder="e.g. Raistar"
                  className="w-full bg-[#08090d] border border-[#232738] rounded-lg px-3 py-2.5 text-sm text-white focus:outline-none focus:border-red-500 font-inter"
                />
              </div>

              <div>
                <label className="block text-xs font-mono text-slate-300 uppercase mb-1">
                  Your Mobile Device Model
                </label>
                <input
                  type="text"
                  value={phoneModel}
                  onChange={e => setPhoneModel(e.target.value)}
                  placeholder="e.g. Galaxy S24 Ultra, iPhone 15 Pro"
                  className="w-full bg-[#08090d] border border-[#232738] rounded-lg px-3 py-2.5 text-sm text-white focus:outline-none focus:border-red-500 font-inter"
                />
              </div>
            </div>
          </div>

          {/* Order Summary */}
          <div className="bg-[#10121a] border border-[#232738] rounded-xl p-6 space-y-4">
            <h3 className="font-rajdhani font-bold text-lg text-white uppercase border-b border-[#232738] pb-3">
              Order Summary
            </h3>

            <div className="space-y-3 max-h-56 overflow-y-auto">
              {items.map(({ product }) => (
                <div key={product.id} className="flex justify-between items-start text-xs font-mono">
                  <div>
                    <span className="text-white block font-semibold">{product.title}</span>
                    <span className="text-[10px] text-red-400 uppercase">{product.tier} Edition</span>
                  </div>
                  <span className="text-white font-bold">
                    {formatPrice(product.price_inr, product.price_usd)}
                  </span>
                </div>
              ))}
            </div>

            <div className="pt-4 border-t border-[#232738] space-y-2 text-xs font-mono text-slate-400">
              <div className="flex justify-between">
                <span>Processor</span>
                <span className="text-white font-bold">Whop Payments</span>
              </div>
              <div className="flex justify-between">
                <span>Account ID</span>
                <span className="text-cyan-400 font-mono">{WHOP_BIZ_ACCOUNT_ID}</span>
              </div>
              <div className="flex justify-between">
                <span>Order Ref</span>
                <span className="text-red-400 font-mono">{orderId || 'Generating...'}</span>
              </div>
              <div className="flex justify-between text-base font-bold text-white pt-2 border-t border-slate-800">
                <span>Price</span>
                <span className="text-emerald-400">Set by Whop Plan</span>
              </div>
            </div>

            <div className="p-3 rounded-lg bg-[#08090d] border border-[#232738] text-[11px] text-slate-400 space-y-1">
              <div className="flex items-center gap-1.5 text-emerald-400 font-bold">
                <ShieldCheck className="w-4 h-4" />
                <span>Zero Browser Fulfillment Security</span>
              </div>
              <p>Entitlements are unlocked exclusively via verified server webhook signatures.</p>
            </div>
          </div>
        </div>

        {/* Right Column: Whop Embedded Checkout Element */}
        <div className="lg:col-span-7 space-y-4">
          <div className="bg-[#10121a] border border-[#232738] rounded-xl p-6 space-y-4">
            <div className="flex items-center justify-between border-b border-[#232738] pb-3">
              <h3 className="font-rajdhani font-bold text-lg text-white uppercase flex items-center gap-2">
                <span className="w-6 h-6 rounded-full bg-red-600 text-white font-mono text-xs flex items-center justify-center">2</span>
                Whop Embedded Checkout
              </h3>
              <span className="bg-red-500/10 text-red-400 border border-red-500/30 px-2 py-0.5 rounded text-[10px] font-mono font-bold">
                EMBEDDED ELEMENT
              </span>
            </div>

            {/* Whop Elements mounting target */}
            <div className="min-h-[460px] bg-[#08090d] rounded-xl border border-[#232738] p-4 relative">
              <div ref={checkoutContainerRef} className="min-h-[420px]" />
              {isLoadingSdk && (
                <div className="absolute inset-0 flex flex-col items-center justify-center p-8 text-center space-y-3">
                  <div className="w-8 h-8 border-2 border-red-500 border-t-transparent rounded-full animate-spin"></div>
                  <p className="font-rajdhani text-sm text-slate-400 uppercase tracking-wider">
                    Mounting Whop Checkout Element...
                  </p>
                </div>
              )}

              {mountError && (
                <div className="absolute inset-0 flex flex-col items-center justify-center p-6 text-center space-y-3 bg-[#08090d]">
                  <p className="text-xs font-mono text-red-400 font-bold">{mountError}</p>
                  <button 
                    onClick={() => window.location.reload()}
                    className="btn-esports-outline text-xs px-4 py-2 inline-flex items-center gap-2"
                  >
                    <RefreshCw className="w-3.5 h-3.5" />
                    Retry
                  </button>
                </div>
              )}
            </div>

            <div className="flex justify-between items-center pt-2">
              <button
                type="button"
                onClick={onCancel}
                className="text-xs font-mono text-slate-400 hover:text-white transition-colors"
              >
                &larr; Cancel & Return to Store
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
