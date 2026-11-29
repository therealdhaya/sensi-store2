import React, { useState } from 'react';
import { Search, Filter, Smartphone, Sparkles, SlidersHorizontal, RotateCcw } from 'lucide-react';
import { Product } from '../types';
import { ProductCard } from '../components/ProductCard';
import { useDevice } from '../context/DeviceContext';

interface ProductsProps {
  products: Product[];
  onViewProduct: (product: Product) => void;
}

export const Products: React.FC<ProductsProps> = ({ products, onViewProduct }) => {
  const { selectedOS, selectedBrand, selectedModel, resetFilter } = useDevice();
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTier, setSelectedTier] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('popular');

  // Filter products
  const filteredProducts = products.filter(p => {
    // Search filter
    if (searchTerm) {
      const matchTitle = p.title.toLowerCase().includes(searchTerm.toLowerCase());
      const matchDesc = p.description.toLowerCase().includes(searchTerm.toLowerCase());
      if (!matchTitle && !matchDesc) return false;
    }

    // Tier filter
    if (selectedTier !== 'all' && p.tier.toLowerCase() !== selectedTier) {
      return false;
    }

    // Device filter
    if (selectedBrand !== 'All') {
      const matchesBrand = p.supported_devices?.some(d => d.toLowerCase().includes(selectedBrand.toLowerCase()));
      if (!matchesBrand) return false;
    }

    if (selectedModel !== 'All') {
      const matchesModel = p.supported_devices?.some(d => d.toLowerCase().includes(selectedModel.toLowerCase()));
      if (!matchesModel) return false;
    }

    return true;
  });

  // Sort products
  const sortedProducts = [...filteredProducts].sort((a, b) => {
    if (sortBy === 'price-low') return a.price_inr - b.price_inr;
    if (sortBy === 'price-high') return b.price_inr - a.price_inr;
    if (sortBy === 'rating') return parseFloat(b.rating) - parseFloat(a.rating);
    return b.review_count - a.review_count; // popular default
  });

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div className="space-y-2">
        <div className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest">
          Digital Sensitivity Marketplace
        </div>
        <h1 className="text-3xl sm:text-4xl font-black font-rajdhani text-white uppercase tracking-wide">
          ALL SENSITIVITY PACKAGES
        </h1>
        <p className="text-sm text-slate-400 max-w-2xl">
          Browse calibrated sensitivity configurations, custom DPI presets, and scope adjustments for all supported smartphones.
        </p>
      </div>

      {/* Active Device Filter Banner */}
      {(selectedBrand !== 'All' || selectedModel !== 'All') && (
        <div className="bg-red-500/10 border border-red-500/30 p-4 rounded-xl flex items-center justify-between text-xs font-mono">
          <div className="flex items-center gap-2 text-white">
            <Smartphone className="w-4 h-4 text-red-500" />
            <span>Filtering for: <strong className="text-red-400">{selectedBrand} {selectedModel !== 'All' ? `(${selectedModel})` : ''}</strong></span>
          </div>
          <button
            onClick={resetFilter}
            className="flex items-center gap-1 text-slate-400 hover:text-white transition-colors underline"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            Reset Filter
          </button>
        </div>
      )}

      {/* Search & Filters Bar */}
      <div className="bg-[#10121a] border border-[#232738] p-4 rounded-xl flex flex-col md:flex-row gap-4 justify-between items-center">
        {/* Search Input */}
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
          <input
            type="text"
            value={searchTerm}
            onChange={e => setSearchTerm(e.target.value)}
            placeholder="Search phone or sensitivity..."
            className="w-full bg-[#08090d] border border-[#232738] rounded-lg pl-9 pr-3 py-2 text-xs font-inter text-white placeholder-slate-500 focus:outline-none focus:border-red-500"
          />
        </div>

        {/* Filter Controls */}
        <div className="flex flex-wrap items-center gap-2 w-full md:w-auto justify-end">
          {/* Tier Selector */}
          <div className="flex items-center bg-[#08090d] border border-[#232738] rounded-lg p-1 text-xs font-mono">
            {['all', 'basic', 'pro', 'premium'].map(tier => (
              <button
                key={tier}
                onClick={() => setSelectedTier(tier)}
                className={`px-3 py-1 rounded capitalize font-semibold transition-colors ${
                  selectedTier === tier
                    ? 'bg-red-600 text-white shadow-sm'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {tier}
              </button>
            ))}
          </div>

          {/* Sort Dropdown */}
          <select
            value={sortBy}
            onChange={e => setSortBy(e.target.value)}
            className="bg-[#08090d] border border-[#232738] rounded-lg px-3 py-1.5 text-xs font-mono text-slate-300 focus:outline-none focus:border-red-500"
          >
            <option value="popular">Most Popular</option>
            <option value="rating">Highest Rated</option>
            <option value="price-low">Price: Low to High</option>
            <option value="price-high">Price: High to Low</option>
          </select>
        </div>
      </div>

      {/* Product Grid */}
      {sortedProducts.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {sortedProducts.map(product => (
            <ProductCard
              key={product.id}
              product={product}
              onViewDetails={onViewProduct}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-20 bg-[#10121a] border border-[#232738] rounded-xl space-y-4">
          <p className="text-lg font-rajdhani font-bold text-slate-300">
            No sensitivity packages found matching your criteria.
          </p>
          <button
            onClick={() => { setSearchTerm(''); setSelectedTier('all'); resetFilter(); }}
            className="btn-esports-outline text-xs"
          >
            Clear All Filters
          </button>
        </div>
      )}
    </div>
  );
};
