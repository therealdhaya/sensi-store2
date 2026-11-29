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
const initialProducts: Product[] = [{
  id: 'bundle-all-sensis',
  title: 'Complete Free Fire Sensi Bundle',
  slug: 'complete-free-fire-sensi-bundle',
  description: 'One complete sensitivity bundle for all supported iPhone and Android devices.',
  tier: 'premium',
  price_inr: 100000,
  price_usd: 10000,
  sensitivity_config: {
    general: 185,
    red_dot: 185,
    scope_2x: 185,
    scope_4x: 170,
    sniper_scope: 150,
    free_look: 150,
    dpi: 440,
    fire_button_size: 48,
    recommended_graphics: 'Smooth',
    high_fps: 'High'
  },
  version: 'v1.0-OB46',
  rating: '5.0',
  review_count: 112,
  supported_devices: [
    'iPhone 16 Pro Max', 'iPhone 16 Pro', 'iPhone 15 Pro Max', 'iPhone 15 Pro',
    'iPhone 15', 'iPhone 14 Pro Max', 'iPhone 14', 'iPhone 13',
    'Galaxy S24 Ultra', 'Galaxy S24+', 'Galaxy S23 Ultra', 'Galaxy S23 FE',
    'Galaxy A55 5G', 'Galaxy A35 5G', 'OnePlus 12', 'OnePlus 12R',
    'OnePlus 11 5G', 'Nord CE 4 5G', 'POCO X6 Pro 5G', 'POCO F6 5G',
    'POCO X5 Pro', 'Redmi Note 13 Pro+ 5G', 'ROG Phone 8 Pro',
    'ROG Phone 7 Ultimate', 'iQOO 12 5G', 'iQOO Neo 9 Pro'
  ]
}];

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
