export type Currency = 'INR' | 'USD';

export interface SensitivityConfig {
  general: number;
  red_dot: number;
  scope_2x: number;
  scope_4x: number;
  sniper_scope: number;
  free_look: number;
  dpi: number;
  fire_button_size: number;
  recommended_graphics: string;
  high_fps: string;
}

export interface Device {
  id: string;
  brand: string;
  model: string;
  os: 'android' | 'ios';
  screen_hz: number;
  generation?: string;
}

export interface Product {
  id: string;
  title: string;
  slug: string;
  description: string;
  tier: 'basic' | 'pro' | 'premium';
  price_inr: number;
  price_usd: number;
  original_price_inr?: number;
  sensitivity_config: SensitivityConfig;
  version: string;
  rating: string;
  review_count: number;
  supported_devices?: string[];
}

export interface CartItem {
  product: Product;
  quantity: number;
}

export interface Order {
  id: string;
  order_number: string;
  customer_email: string;
  customer_name?: string;
  selected_device?: string;
  currency: Currency;
  total_amount: number;
  status: 'pending' | 'processing' | 'paid' | 'failed' | 'refunded';
  created_at?: string;
  entitlements?: Array<{
    id: string;
    download_token: string;
    product_title?: string;
  }>;
}
