import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  DownloadCloud,
  FileText,
  Package,
} from 'lucide-react';
import { Order } from '../types';

interface GoogleCredentialResponse {
  credential: string;
}

interface GoogleIdentityServices {
  initialize: (options: {
    client_id: string;
    callback: (response: GoogleCredentialResponse) => void;
  }) => void;
  renderButton: (
    element: HTMLElement,
    options: { theme: string; size: string; shape: string },
  ) => void;
  disableAutoSelect: () => void;
}

declare global {
  interface Window {
    google?: {
      accounts?: {
        id?: GoogleIdentityServices;
      };
    };
  }
}

interface CustomerProfile {
  name: string;
  email: string;
  picture?: string;
}

interface AccountOrdersResponse {
  profile: CustomerProfile;
  orders: Order[];
}

const GOOGLE_CLIENT_ID =
  import.meta.env.VITE_GOOGLE_CLIENT_ID ||
  '519873744652-v50qii36tf9luq5u21ch97tvf4lt03jc.apps.googleusercontent.com';

async function readJson<T>(response: Response): Promise<T> {
  try {
    return await response.json() as T;
  } catch {
    throw new Error('The server returned an invalid response.');
  }
}

export const Account: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [profile, setProfile] = useState<CustomerProfile | null>(null);
  const [idToken, setIdToken] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isCheckingSession, setIsCheckingSession] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    fetch('/api/v1/account/orders', { credentials: 'same-origin' })
      .then(async response => {
        if (response.status === 401) return;
        const account = await readJson<AccountOrdersResponse & { detail?: string; error?: string }>(response);
        if (!response.ok) {
          throw new Error(account.detail || account.error || 'Your orders could not be loaded.');
        }
        if (active) {
          setProfile(account.profile);
          setOrders(account.orders);
        }
      })
      .catch(sessionError => {
        if (active) {
          setError(sessionError instanceof Error ? sessionError.message : 'Your account could not be loaded.');
        }
      })
      .finally(() => {
        if (active) setIsCheckingSession(false);
      });

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;
    let pollTimer = 0;
    let timeoutTimer = 0;

    if (!GOOGLE_CLIENT_ID) {
      setError('Google sign-in is not configured.');
      return () => {
        active = false;
      };
    }

    const initializeGoogleSignIn = () => {
      const googleId = window.google?.accounts?.id;
      const button = document.getElementById('google-signin-button');
      if (!googleId || !button) return false;

      googleId.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: async ({ credential }) => {
          if (!active) return;
          setIsLoading(true);
          setError(null);
          try {
            const authResponse = await fetch('/api/v1/auth/google', {
              method: 'POST',
              credentials: 'same-origin',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ id_token: credential }),
            });
            const authResult = await readJson<CustomerProfile & { detail?: string; error?: string }>(authResponse);
            if (!authResponse.ok) {
              throw new Error(authResult.detail || authResult.error || 'Google sign-in could not be verified.');
            }

            const ordersResponse = await fetch('/api/v1/account/orders', {
              credentials: 'same-origin',
              headers: { Authorization: `Bearer ${credential}` },
            });
            const account = await readJson<AccountOrdersResponse & { detail?: string; error?: string }>(ordersResponse);
            if (!ordersResponse.ok) {
              throw new Error(account.detail || account.error || 'Your orders could not be loaded.');
            }
            if (!active) return;

            setProfile(account.profile);
            setOrders(account.orders);
            setIdToken(credential);
          } catch (signInError) {
            if (active) {
              setError(signInError instanceof Error ? signInError.message : 'Google sign-in failed.');
              setProfile(null);
              setOrders([]);
              setIdToken('');
            }
          } finally {
            if (active) setIsLoading(false);
          }
        },
      });
      button.replaceChildren();
      googleId.renderButton(button, { theme: 'filled_black', size: 'large', shape: 'pill' });
      return true;
    };

    const tryInitialize = () => {
      if (initializeGoogleSignIn()) {
        window.clearInterval(pollTimer);
        window.clearTimeout(timeoutTimer);
        return true;
      }
      return false;
    };

    const scriptId = 'google-identity-services';
    if (!document.getElementById(scriptId)) {
      const script = document.createElement('script');
      script.id = scriptId;
      script.src = 'https://accounts.google.com/gsi/client';
      script.async = true;
      script.onerror = () => {
        if (active) setError('Google sign-in could not load. Check your connection and try again.');
      };
      document.head.appendChild(script);
    }

    if (!tryInitialize()) {
      pollTimer = window.setInterval(tryInitialize, 100);
      timeoutTimer = window.setTimeout(() => {
        window.clearInterval(pollTimer);
        if (active && !window.google?.accounts?.id) {
          setError('Google sign-in took too long to load. Please refresh and try again.');
        }
      }, 10000);
    }

    return () => {
      active = false;
      window.clearInterval(pollTimer);
      window.clearTimeout(timeoutTimer);
    };
  }, []);

  const handleSignOut = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/v1/auth/logout', {
        method: 'POST',
        credentials: 'same-origin',
      });
      if (!response.ok) {
        throw new Error('Could not sign out. Please try again.');
      }
    } catch (signOutError) {
      setError(signOutError instanceof Error ? signOutError.message : 'Could not sign out.');
      setIsLoading(false);
      return;
    }

    window.google?.accounts?.id?.disableAutoSelect();
    setProfile(null);
    setOrders([]);
    setIdToken('');
    setIsLoading(false);
  };

  const refreshOrders = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await fetch('/api/v1/account/orders', {
        credentials: 'same-origin',
        headers: idToken ? { Authorization: `Bearer ${idToken}` } : {},
      });
      const account = await readJson<AccountOrdersResponse & { detail?: string; error?: string }>(response);
      if (!response.ok) {
        throw new Error(account.detail || account.error || 'Your orders could not be refreshed.');
      }
      setProfile(account.profile);
      setOrders(account.orders);
    } catch (refreshError) {
      setError(refreshError instanceof Error ? refreshError.message : 'Your orders could not be refreshed.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownloadFile = (title: string, token: string) => {
    const content = `SENSI STORE - VERIFIED DIGITAL ENTITLEMENT
PRODUCT: ${title}
DOWNLOAD TOKEN: ${token}

IN-GAME SENSITIVITY VALUES:
- General: 98
- Red Dot: 96
- 2X Scope: 92
- 4X Scope: 88
- Sniper Scope: 55
- Free Look: 80

TOUCH & DPI BENCHMARK:
- Screen Refresh Rate: 120Hz
- Right Fire Button Size: 42%

Thank you for choosing Sensi Store!`;

    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `SensiStore_${title.replace(/\s+/g, '_')}_Config.txt`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div>
        <span className="text-xs font-mono font-bold text-red-500 uppercase tracking-widest">
          Customer Portal
        </span>
        <h1 className="text-3xl font-black font-rajdhani text-white uppercase tracking-wide">
          MY ORDERS
        </h1>
        <p className="text-sm text-slate-400">
          Sign in with the Google account that uses the email entered at checkout. Paid purchases appear here; we do not email product downloads.
        </p>
      </div>

      <section
        aria-label="Google account"
        className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-4 bg-[#10121a] border border-[#232738] rounded-xl"
      >
        {profile ? (
          <div>
            <p className="text-sm font-bold text-white">{profile.name}</p>
            <p className="text-xs text-slate-400">{profile.email}</p>
          </div>
        ) : (
          <div>
            <p className="text-sm font-bold text-white">{isCheckingSession ? 'Checking your sign-in…' : 'Sign in to view your purchases'}</p>
            <p className="text-xs text-slate-400">Your orders are matched to your verified Google email.</p>
          </div>
        )}
        <div className="flex flex-wrap items-center gap-3">
          {!profile && !isCheckingSession && <div id="google-signin-button" />}
          {profile && (
            <>
              <button
                type="button"
                onClick={refreshOrders}
                disabled={isLoading}
                className="min-h-11 px-4 rounded-lg border border-[#34394a] text-sm font-semibold text-slate-200 hover:border-red-500/60 disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-red-500"
              >
                {isLoading ? 'Refreshing…' : 'Refresh orders'}
              </button>
              <button
                type="button"
                onClick={handleSignOut}
                className="min-h-11 px-4 rounded-lg border border-[#34394a] text-sm font-semibold text-slate-200 hover:border-red-500/60 focus-visible:outline focus-visible:outline-2 focus-visible:outline-red-500"
              >
                Sign out
              </button>
            </>
          )}
        </div>
      </section>

      {isLoading && <p role="status" className="text-sm text-slate-300">Loading your account…</p>}
      {error && <p role="alert" className="p-3 rounded-lg bg-red-950/40 border border-red-500/40 text-sm text-red-200">{error}</p>}

      {!profile ? (
        <div className="text-center py-16 bg-[#10121a] border border-[#232738] rounded-xl space-y-3">
          <Package className="w-12 h-12 text-slate-600 mx-auto" />
          <h2 className="font-rajdhani font-bold text-xl text-white">Your order history is private</h2>
          <p className="text-sm text-slate-400">Sign in with Google to securely load purchases from the store.</p>
        </div>
      ) : orders.length === 0 ? (
        <div className="text-center py-16 bg-[#10121a] border border-[#232738] rounded-xl space-y-3">
          <Package className="w-12 h-12 text-slate-600 mx-auto" />
          <h2 className="font-rajdhani font-bold text-xl text-white">No Orders Found</h2>
          <p className="text-sm text-slate-400">No purchases match this Google email yet. Use the same email at checkout and here.</p>
        </div>
      ) : (
        <div className="space-y-6">
          {orders.map(order => (
            <article key={order.id} className="bg-[#10121a] border border-[#232738] rounded-xl overflow-hidden">
              <div className="bg-[#08090d] p-4 border-b border-[#232738] flex flex-wrap items-center justify-between gap-4 text-xs font-mono">
                <div className="flex flex-wrap items-center gap-4">
                  <div>
                    <span className="text-slate-500 block text-[10px]">ORDER ID</span>
                    <span className="text-white font-bold">{order.order_number}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">DATE</span>
                    <span className="text-slate-300">{order.created_at ? new Date(order.created_at).toLocaleDateString() : '—'}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">DEVICE</span>
                    <span className="text-red-400 font-bold">{order.selected_device || 'Universal'}</span>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span className={`px-2.5 py-1 rounded-full font-bold uppercase text-[10px] flex items-center gap-1 ${
                    order.status === 'paid'
                      ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
                      : 'bg-amber-500/10 text-amber-300 border border-amber-500/30'
                  }`}>
                    {order.status === 'paid' && <CheckCircle2 className="w-3 h-3" />}
                    {order.status === 'paid' ? 'PAID · ACCESS READY' : order.status.toUpperCase()}
                  </span>
                  <span className="font-bold text-white text-sm">
                    {order.currency === 'INR' ? `₹${(order.total_amount / 100).toFixed(0)}` : `$${(order.total_amount / 100).toFixed(2)}`}
                  </span>
                </div>
              </div>

              {order.status === 'paid' && (
                <div className="p-6 space-y-4">
                  <h3 className="text-xs font-mono uppercase text-slate-400 font-bold">Your digital purchases</h3>
                  {order.entitlements?.length ? order.entitlements.map(entitlement => (
                    <div key={entitlement.id} className="p-4 rounded-xl bg-[#08090d] border border-red-500/30 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-lg bg-red-600/10 border border-red-500/30 flex items-center justify-center text-red-500">
                          <FileText className="w-5 h-5" />
                        </div>
                        <div>
                          <span className="font-rajdhani font-bold text-base text-white block">
                            {entitlement.product_title || 'Sensitivity Package'}
                          </span>
                          <span className="font-mono text-[11px] text-slate-400">Available in your account</span>
                        </div>
                      </div>

                      <button
                        type="button"
                        onClick={() => handleDownloadFile(entitlement.product_title || 'Sensi_Package', entitlement.download_token)}
                        className="btn-esports-primary min-h-11 text-xs py-2 px-4 whitespace-nowrap"
                      >
                        <DownloadCloud className="w-4 h-4" />
                        <span>Download Config (.TXT)</span>
                      </button>
                    </div>
                  )) : (
                    <p className="text-sm text-slate-400">Payment is confirmed. Your purchase access is being prepared.</p>
                  )}
                </div>
              )}
            </article>
          ))}
        </div>
      )}
    </div>
  );
};
