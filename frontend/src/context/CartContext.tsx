import React, { createContext, useContext, useState, useEffect } from 'react';
import { Product, CartItem, Currency } from '../types';

interface CartContextType {
  items: CartItem[];
  currency: Currency;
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
      const items = saved ? JSON.parse(saved) : [];
      return Array.isArray(items)
        ? items.filter(item => item?.product?.slug === 'complete-free-fire-sensi-bundle')
        : [];
    } catch {
      return [];
    }
  });

  const currency: Currency = 'USD';

  const [isCartOpen, setIsCartOpen] = useState(false);
  const [couponCode, setCouponCode] = useState<string>('');

  useEffect(() => {
    localStorage.setItem('sensi_cart', JSON.stringify(items));
  }, [items]);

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
    return acc + item.product.price_usd;
  }, 0);

  // 10% coupon discount if coupon is applied
  const discount = couponCode === 'SENSI10' ? Math.round(subtotal * 0.1) : 0;
  const finalTotal = Math.max(0, subtotal - discount);

  const formatPrice = (_inrMinor: number, usdMinor: number) => {
    return `$${(usdMinor / 100).toFixed(2)}`;
  };

  return (
    <CartContext.Provider value={{
      items,
      currency,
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
