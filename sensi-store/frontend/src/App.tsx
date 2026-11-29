import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { MobileNav } from './components/MobileNav';
import { Footer } from './components/Footer';
import { CartDrawer } from './components/CartDrawer';
import { CartProvider } from './context/CartContext';
import { DeviceProvider } from './context/DeviceContext';
import { Home } from './pages/Home';
import { Products } from './pages/Products';
import { ProductDetail } from './pages/ProductDetail';
import { Checkout } from './pages/Checkout';
import { Account } from './pages/Account';
import { Admin } from './pages/Admin';
import { DeviceFinder } from './components/DeviceFinder';
import { Product, Order } from './types';

// Fallback initial products matching backend seed data
const initialProducts: Product[] = [
  {
    id: 'prod_1',
    title: 'iPhone 15/16 Pro Series - Esports Pro Sensi',
    slug: 'iphone-15-16-pro-esports',
    description: 'Tuned specifically for iOS 120Hz ProMotion touch sampling. Flawless drag-shot tracking without scope drift.',
    tier: 'premium',
    price_inr: 14900,
    price_usd: 10000,
    original_price_inr: 29900,
    sensitivity_config: {
      general: 98,
      red_dot: 96,
      scope_2x: 92,
      scope_4x: 88,
      sniper_scope: 55,
      free_look: 80,
      dpi: 0,
      fire_button_size: 42,
      recommended_graphics: 'Ultra',
      high_fps: 'High'
    },
    version: 'v1.0-OB46',
    rating: '5.0',
    review_count: 89,
    supported_devices: ['iPhone 16 Pro Max', 'iPhone 16 Pro', 'iPhone 15 Pro Max', 'iPhone 15 Pro']
  },
  {
    id: 'prod_2',
    title: 'Samsung Galaxy S Series - Pro Headshot Sensi',
    slug: 'samsung-s23-s24-pro-sensi',
    description: 'Engineered for Dynamic AMOLED 2X 120Hz displays. Calibrated with custom DPI and touch sensitivity multipliers.',
    tier: 'pro',
    price_inr: 9900,
    price_usd: 10000,
    original_price_inr: 19900,
    sensitivity_config: {
      general: 96,
      red_dot: 94,
      scope_2x: 89,
      scope_4x: 85,
      sniper_scope: 52,
      free_look: 75,
      dpi: 440,
      fire_button_size: 48,
      recommended_graphics: 'Standard',
      high_fps: 'High'
    },
    version: 'v1.0-OB46',
    rating: '4.9',
    review_count: 64,
    supported_devices: ['Galaxy S24 Ultra', 'Galaxy S24+', 'Galaxy S23 Ultra', 'Galaxy S23 FE']
  },
  {
    id: 'prod_3',
    title: 'OnePlus High Refresh Sensi Pack',
    slug: 'oneplus-11-12-high-refresh-sensi',
    description: 'Optimized for OxygenOS HyperBoost touch sampling engine. Fast scope acquisition and reliable recoil recovery.',
    tier: 'pro',
    price_inr: 9900,
    price_usd: 10000,
    original_price_inr: 18900,
    sensitivity_config: {
      general: 95,
      red_dot: 92,
      scope_2x: 88,
      scope_4x: 84,
      sniper_scope: 50,
      free_look: 78,
      dpi: 420,
      fire_button_size: 45,
      recommended_graphics: 'Smooth',
      high_fps: 'High'
    },
    version: 'v1.0-OB46',
    rating: '4.8',
    review_count: 42,
    supported_devices: ['OnePlus 12', 'OnePlus 12R', 'OnePlus 11 5G']
  },
  {
    id: 'prod_4',
    title: 'POCO & Xiaomi Speed Sensi Guide',
    slug: 'poco-xiaomi-speed-sensi',
    description: 'High-performance configuration for POCO and Redmi Note series. Combines custom DPI with tuned drag sensitivity.',
    tier: 'basic',
    price_inr: 4900,
    price_usd: 10000,
    original_price_inr: 9900,
    sensitivity_config: {
      general: 94,
      red_dot: 90,
      scope_2x: 85,
      scope_4x: 80,
      sniper_scope: 48,
      free_look: 70,
      dpi: 392,
      fire_button_size: 52,
      recommended_graphics: 'Smooth',
      high_fps: 'High'
    },
    version: 'v1.0-OB46',
    rating: '4.7',
    review_count: 56,
    supported_devices: ['POCO X6 Pro 5G', 'POCO F6 5G', 'POCO X5 Pro', 'Redmi Note 13 Pro+ 5G']
  },
  {
    id: 'prod_5',
    title: 'ASUS ROG & iQOO Ultra Tournament Pack',
    slug: 'rog-iqoo-ultra-tournament-pack',
    description: 'Extreme competitive preset designed for 144Hz & 165Hz screen refresh rates. Max responsive flick calibration.',
    tier: 'premium',
    price_inr: 19900,
    price_usd: 10000,
    original_price_inr: 39900,
    sensitivity_config: {
      general: 100,
      red_dot: 98,
      scope_2x: 95,
      scope_4x: 92,
      sniper_scope: 60,
      free_look: 88,
      dpi: 480,
      fire_button_size: 40,
      recommended_graphics: 'Standard',
      high_fps: 'High'
    },
    version: 'v1.0-OB46',
    rating: '5.0',
    review_count: 112,
    supported_devices: ['ROG Phone 8 Pro', 'ROG Phone 7 Ultimate', 'iQOO 12 5G', 'iQOO Neo 9 Pro']
  }
];

export function App() {
  const [currentView, setCurrentView] = useState<'home' | 'products' | 'product-detail' | 'device-finder' | 'checkout' | 'account' | 'admin'>('home');
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [products, setProducts] = useState<Product[]>(initialProducts);

  // Attempt to fetch live products from backend if running
  useEffect(() => {
    fetch('/api/v1/products')
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data) && data.length > 0) {
          setProducts(data);
        }
      })
      .catch(() => {
        // Fallback to initial embedded products
      });
  }, []);

  const handleViewProduct = (product: Product) => {
    setSelectedProduct(product);
    setCurrentView('product-detail');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleOrderSuccess = (order: Order) => {
    setCurrentView('account');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <DeviceProvider>
      <CartProvider>
        <div className="min-h-screen bg-[#08090d] text-slate-100 flex flex-col justify-between">
          <Navbar 
            currentView={currentView} 
            setCurrentView={view => {
              setCurrentView(view as any);
              window.scrollTo({ top: 0, behavior: 'smooth' });
            }} 
          />

          <main className="flex-1">
            {currentView === 'home' && (
              <Home 
                products={products}
                onViewProduct={handleViewProduct}
                onExploreAll={() => {
                  setCurrentView('products');
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
                onNavigateDeviceFinder={() => {
                  setCurrentView('device-finder');
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
              />
            )}

            {currentView === 'products' && (
              <Products 
                products={products}
                onViewProduct={handleViewProduct}
              />
            )}

            {currentView === 'product-detail' && selectedProduct && (
              <ProductDetail 
                product={selectedProduct}
                onBack={() => setCurrentView('products')}
                onProceedToCheckout={() => setCurrentView('checkout')}
              />
            )}

            {currentView === 'device-finder' && (
              <div className="max-w-4xl mx-auto px-4 py-10 space-y-6">
                <DeviceFinder onSearchComplete={() => setCurrentView('products')} />
              </div>
            )}

            {currentView === 'checkout' && (
              <Checkout 
                onOrderSuccess={handleOrderSuccess}
                onCancel={() => setCurrentView('home')}
              />
            )}

            {currentView === 'account' && (
              <Account />
            )}

            {currentView === 'admin' && (
              <Admin products={products} />
            )}
          </main>

          <Footer />
          <MobileNav 
            currentView={currentView} 
            setCurrentView={view => {
              setCurrentView(view as any);
              window.scrollTo({ top: 0, behavior: 'smooth' });
            }} 
          />
          <CartDrawer onProceedToCheckout={() => setCurrentView('checkout')} />
        </div>
      </CartProvider>
    </DeviceProvider>
  );
}

export default App;
