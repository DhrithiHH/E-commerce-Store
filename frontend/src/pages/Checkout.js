import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { api, endpoints } from '../api/api';

/* Load Razorpay checkout script dynamically */
const loadRazorpayScript = () =>
  new Promise((resolve) => {
    if (window.Razorpay) { resolve(true); return; }
    const script = document.createElement('script');
    script.src = 'https://checkout.razorpay.com/v1/checkout.js';
    script.onload = () => resolve(true);
    script.onerror = () => resolve(false);
    document.body.appendChild(script);
  });

const Checkout = () => {
  const [step, setStep] = useState(1);           // 1 = shipping, 2 = payment
  const [loading, setLoading] = useState(false);
  const [paymentConfig, setPaymentConfig] = useState(null);  // null = not fetched yet
  const [paymentError, setPaymentError] = useState('');
  const [formData, setFormData] = useState({
    firstName: '',
    lastName: '',
    email: '',
    address: '',
    city: '',
    state: '',
    zipCode: '',
    phone: ''
  });

  const { cartItems, getCartTotal, clearCart } = useCart();
  const navigate = useNavigate();

  const cartTotal = getCartTotal();
  const tax = cartTotal * 0.18;                       // 18% GST
  const shipping = cartTotal >= 500 ? 0 : 49;        // Free over ₹500
  const total = cartTotal + tax + shipping;

  /* Fetch Razorpay config on mount so we can show/hide the Pay button early */
  useEffect(() => {
    api.get(endpoints.orders.paymentConfig)
      .then(res => setPaymentConfig(res.data))
      .catch(() => setPaymentConfig({ razorpay_configured: false }));
  }, []);

  const formatPrice = (price) =>
    new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(price);

  const handleInputChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  /* Step 1 → Step 2 */
  const handleShippingSubmit = (e) => {
    e.preventDefault();
    setPaymentError('');
    setStep(2);
  };

  /* Full Razorpay payment flow */
  const handlePayNow = async () => {
    setPaymentError('');
    setLoading(true);

    try {
      // 1. Create the order in our database
      const orderResp = await api.post(endpoints.orders.create, {
        shipping_address: {
          first_name: formData.firstName,
          last_name: formData.lastName,
          address: formData.address,
          city: formData.city,
          state: formData.state,
          zip_code: formData.zipCode,
          country: 'India',
          phone: formData.phone
        },
        payment_method: 'razorpay'
      });
      const order = orderResp.data;

      // 2. Create the Razorpay order via backend
      let rzpData;
      try {
        const rzpResp = await api.post(endpoints.orders.razorpay(order.id));
        rzpData = rzpResp.data;
      } catch (err) {
        const status = err.response?.status;
        const detail = err.response?.data?.detail || 'Payment initiation failed';
        if (status === 503) {
          setPaymentError('Online payment is currently unavailable. Razorpay is not configured. Your order has been placed in pending status.');
        } else {
          setPaymentError(detail);
        }
        setLoading(false);
        return;
      }

      // 3. Load Razorpay JS SDK
      const scriptLoaded = await loadRazorpayScript();
      if (!scriptLoaded) {
        setPaymentError('Failed to load Razorpay SDK. Please check your internet connection.');
        setLoading(false);
        return;
      }

      // 4. Open Razorpay checkout modal
      const options = {
        key: rzpData.razorpay_key_id,
        amount: rzpData.amount,           // in paise
        currency: rzpData.currency,
        name: 'E-Commerce Store',
        description: `Order #${order.id}`,
        order_id: rzpData.razorpay_order_id,
        prefill: {
          name: `${formData.firstName} ${formData.lastName}`,
          contact: formData.phone,
          email: formData.email
        },
        theme: { color: '#4f46e5' },

        handler: async (response) => {
          // 5. Backend verifies the payment signature — never trust frontend alone
          try {
            await api.post(endpoints.orders.verifyPayment, {
              order_id: order.id,
              razorpay_order_id: response.razorpay_order_id,
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_signature: response.razorpay_signature
            });
            await clearCart();
            navigate('/orders');
          } catch (verifyErr) {
            const msg = verifyErr.response?.data?.detail || 'Payment verification failed';
            setPaymentError(`Payment error: ${msg}. Please contact support with order ID: ${order.id}`);
            setLoading(false);
          }
        },

        modal: {
          ondismiss: () => {
            setPaymentError('Payment was cancelled. Your order is saved — you can retry payment from your orders page.');
            setLoading(false);
          }
        }
      };

      const rzp = new window.Razorpay(options);
      rzp.on('payment.failed', (response) => {
        setPaymentError(`Payment failed: ${response.error.description}. Order ID: ${order.id}`);
        setLoading(false);
      });
      rzp.open();

    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Something went wrong';
      setPaymentError(msg);
      setLoading(false);
    }
  };

  /* Empty cart guard */
  if (cartItems.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Your cart is empty</h2>
          <button onClick={() => navigate('/products')} className="btn-primary">
            Browse Products
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Checkout</h1>

        {/* Step indicator */}
        <div className="flex items-center mb-8">
          {['Shipping', 'Payment'].map((label, i) => (
            <React.Fragment key={label}>
              <div className={`flex items-center justify-center w-8 h-8 rounded-full text-sm font-semibold
                ${step > i + 1 ? 'bg-green-500 text-white' : step === i + 1 ? 'bg-indigo-600 text-white' : 'bg-gray-200 text-gray-500'}`}>
                {step > i + 1 ? '✓' : i + 1}
              </div>
              <span className={`ml-2 text-sm font-medium ${step === i + 1 ? 'text-indigo-600' : 'text-gray-500'}`}>{label}</span>
              {i < 1 && <div className="flex-1 mx-4 h-px bg-gray-300" />}
            </React.Fragment>
          ))}
        </div>

        <div className="grid lg:grid-cols-3 gap-8">

          {/* ── Left panel ── */}
          <div className="lg:col-span-2">

            {/* Step 1 — Shipping */}
            {step === 1 && (
              <form onSubmit={handleShippingSubmit} className="bg-white rounded-lg shadow-soft p-6 space-y-4">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">Shipping Information</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <input type="text" name="firstName" placeholder="First Name *" value={formData.firstName}
                    onChange={handleInputChange} required className="input-field" />
                  <input type="text" name="lastName" placeholder="Last Name *" value={formData.lastName}
                    onChange={handleInputChange} required className="input-field" />
                  <input type="email" name="email" placeholder="Email *" value={formData.email}
                    onChange={handleInputChange} required className="input-field" />
                  <input type="tel" name="phone" placeholder="Phone *" value={formData.phone}
                    onChange={handleInputChange} required className="input-field" />
                  <input type="text" name="address" placeholder="Address *" value={formData.address}
                    onChange={handleInputChange} required className="input-field md:col-span-2" />
                  <input type="text" name="city" placeholder="City *" value={formData.city}
                    onChange={handleInputChange} required className="input-field" />
                  <input type="text" name="state" placeholder="State *" value={formData.state}
                    onChange={handleInputChange} required className="input-field" />
                  <input type="text" name="zipCode" placeholder="PIN Code *" value={formData.zipCode}
                    onChange={handleInputChange} required className="input-field" />
                </div>
                <div className="flex justify-end pt-2">
                  <button type="submit" className="btn-primary">Continue to Payment →</button>
                </div>
              </form>
            )}

            {/* Step 2 — Payment */}
            {step === 2 && (
              <div className="bg-white rounded-lg shadow-soft p-6 space-y-6">
                <h2 className="text-xl font-semibold text-gray-900">Payment</h2>

                {/* Shipping summary */}
                <div className="bg-gray-50 rounded-lg p-4 text-sm text-gray-700 space-y-1">
                  <p className="font-medium text-gray-900">Shipping to:</p>
                  <p>{formData.firstName} {formData.lastName}</p>
                  <p>{formData.address}, {formData.city}, {formData.state} – {formData.zipCode}</p>
                  <p>{formData.phone}</p>
                </div>

                {/* Payment error banner */}
                {paymentError && (
                  <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                    <div className="flex items-start space-x-3">
                      <svg className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                      </svg>
                      <p className="text-sm text-red-700">{paymentError}</p>
                    </div>
                  </div>
                )}

                {/* Razorpay payment area */}
                {paymentConfig === null ? (
                  <div className="flex items-center justify-center py-6">
                    <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-indigo-600"></div>
                    <span className="ml-3 text-sm text-gray-500">Loading payment options…</span>
                  </div>
                ) : paymentConfig.razorpay_configured ? (
                  <div className="space-y-4">
                    <div className="flex items-center space-x-3 p-4 border-2 border-indigo-200 bg-indigo-50 rounded-lg">
                      <svg className="w-8 h-8 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
                      </svg>
                      <div>
                        <p className="font-medium text-gray-900">Pay with Razorpay</p>
                        <p className="text-xs text-gray-500">UPI, Cards, Net Banking &amp; Wallets</p>
                      </div>
                    </div>
                    <p className="text-xs text-gray-400 text-center">
                      You'll be redirected to Razorpay's secure payment page. Your payment is protected by 256-bit SSL encryption.
                    </p>
                  </div>
                ) : (
                  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                    <div className="flex items-start space-x-3">
                      <svg className="w-5 h-5 text-yellow-500 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                      </svg>
                      <div>
                        <p className="text-sm font-medium text-yellow-800">Online payment is currently unavailable</p>
                        <p className="text-sm text-yellow-700 mt-1">Razorpay is not configured. Please contact the store owner.</p>
                      </div>
                    </div>
                  </div>
                )}

                <div className="flex justify-between pt-2">
                  <button type="button" onClick={() => { setPaymentError(''); setStep(1); }} className="btn-secondary">
                    ← Back
                  </button>
                  {paymentConfig?.razorpay_configured && (
                    <button
                      onClick={handlePayNow}
                      disabled={loading}
                      className="btn-primary flex items-center space-x-2"
                    >
                      {loading ? (
                        <>
                          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                          <span>Processing…</span>
                        </>
                      ) : (
                        <span>Pay {formatPrice(total)}</span>
                      )}
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* ── Order summary ── */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-soft p-6 sticky top-8">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Order Summary</h2>

              <div className="space-y-3 mb-6">
                {cartItems.map((item) => (
                  <div key={item.product_id} className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-gray-100 rounded flex items-center justify-center overflow-hidden flex-shrink-0">
                      {item.image_url ? (
                        <img src={item.image_url} alt={item.name} className="w-full h-full object-cover rounded"
                          onError={(e) => { e.target.style.display = 'none'; }} />
                      ) : (
                        <svg className="w-6 h-6 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                            d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                        </svg>
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-gray-900 truncate">{item.name}</p>
                      <p className="text-xs text-gray-500">Qty: {item.quantity}</p>
                    </div>
                    <span className="text-sm font-medium text-gray-900 flex-shrink-0">
                      {formatPrice(item.subtotal)}
                    </span>
                  </div>
                ))}
              </div>

              <div className="border-t border-gray-200 pt-4 space-y-2">
                <div className="flex justify-between text-sm text-gray-600">
                  <span>Subtotal</span><span>{formatPrice(cartTotal)}</span>
                </div>
                <div className="flex justify-between text-sm text-gray-600">
                  <span>GST (18%)</span><span>{formatPrice(tax)}</span>
                </div>
                <div className="flex justify-between text-sm text-gray-600">
                  <span>Shipping</span>
                  <span>{shipping === 0 ? <span className="text-green-600">Free</span> : formatPrice(shipping)}</span>
                </div>
                <div className="border-t border-gray-200 pt-2">
                  <div className="flex justify-between text-lg font-bold text-gray-900">
                    <span>Total</span><span>{formatPrice(total)}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
};

export default Checkout;
