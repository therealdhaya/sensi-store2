import React, { createContext, useContext, useState, useEffect } from 'react';
import { Product, CartItem, Currency } from '../types';

interface CartContextType {
  items: CartItem[];
  currency: Currency;
  setCurrency: (c: Currency) => void;
  addToCart: (product: Product) => void;
  removeFromCart: (productId: string) => void;
  clearCart: () => void;
  totalCount: number;
  subtotal: number;
  discount: number;
  finalTotal: number;
  isCartOpen: boolean;
  setIsCartOpen: (open: boolean) => void;
  formatPrice: (inrMinor: number, usdMinor: number) => string;
}

const CartContext = createContext<CartContextType | undefined>(undefined);

export const CartProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [items, setItems] = useState<CartItem[]>(() => {
    try {
      const saved = localStorage.getItem('sensi_cart');
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });

  const [currency, setCurrency] = useState<Currency>(() => {
    return (localStorage.getItem('sensi_currency') as Currency) || 'USD';
  });

  const [isCartOpen, setIsCartOpen] = useState(false);
  const [couponCode, setCouponCode] = useState<string>('');

  useEffect(() => {
    localStorage.setItem('sensi_cart', JSON.stringify(items));
  }, [items]);

  useEffect(() => {
    localStorage.setItem('sensi_currency', currency);
  }, [currency]);

  const addToCart = (product: Product) => {
    setItems(prev => {
      const exists = prev.find(item => item.product.id === product.id);
      if (exists) {
        return prev; // Digital products: max quantity 1 per item
      }
      return [...prev, { product, quantity: 1 }];
    });
    setIsCartOpen(true);
  };

  const removeFromCart = (productId: string) => {
    setItems(prev => prev.filter(item => item.product.id !== productId));
  };

  const clearCart = () => {
    setItems([]);
  };

  const totalCount = items.length;

  const subtotal = items.reduce((acc, item) => {
    const price = currency === 'INR' ? item.product.price_inr : item.product.price_usd;
    return acc + price;
  }, 0);

  // 10% coupon discount if coupon is applied
  const discount = couponCode === 'SENSI10' ? Math.round(subtotal * 0.1) : 0;
  const finalTotal = Math.max(0, subtotal - discount);

  const formatPrice = (inrMinor: number, usdMinor: number) => {
    if (currency === 'INR') {
      const rupees = (inrMinor / 100).toFixed(0);
      return `₹${rupees}`;
    } else {
      const dollars = (usdMinor / 100).toFixed(2);
      return `$${dollars}`;
    }
  };

  return (
    <CartContext.Provider value={{
      items,
      currency,
      setCurrency,
      addToCart,
      removeFromCart,
      clearCart,
      totalCount,
      subtotal,
      discount,
      finalTotal,
      isCartOpen,
      setIsCartOpen,
      formatPrice
    }}>
      {children}
    </CartContext.Provider>
  );
};

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) throw new Error('useCart must be used within a CartProvider');
  return context;
};
