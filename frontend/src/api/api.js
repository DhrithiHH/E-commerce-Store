import axios from 'axios';

// API Base URL — localhost development
const baseURL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance with HTTPS
const api = axios.create({
  baseURL: baseURL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    console.log('🚀 API Request ->', config.baseURL + config.url);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API endpoints with versioning
export const endpoints = {
  // Auth
  auth: {
    login: '/api/v1/auth/login',
    signup: '/api/v1/auth/signup',
    logout: '/api/v1/auth/logout',
    me: '/api/v1/auth/me',
    refresh: '/api/v1/auth/refresh',
  },
  
  // Products
  products: {
    list: '/api/v1/products/',  // Add trailing slash to avoid redirect
    detail: (id) => `/api/v1/products/${id}`,
    categories: '/api/v1/products/categories',
    featured: '/api/v1/products/featured',
    search: '/api/v1/products/search/suggestions',
  },
  
  // Cart
  cart: {
    get: '/api/v1/cart',
    add: '/api/v1/cart/add',
    update: (id) => `/api/v1/cart/items/${id}`,
    remove: (id) => `/api/v1/cart/items/${id}`,
    clear: '/api/v1/cart',
    count: '/api/v1/cart/count',
  },
  
  // Orders
  orders: {
    create: '/api/v1/orders',
    list: '/api/v1/orders',
    detail: (id) => `/api/v1/orders/${id}`,
    razorpay: (id) => `/api/v1/orders/${id}/razorpay`,
    verifyPayment: '/api/v1/orders/verify-payment',
    paymentConfig: '/api/v1/orders/payment-config',
  },
  
  // Admin
  admin: {
    stats: '/api/v1/admin/stats',
    products: {
      list: '/api/v1/admin/products',
      create: '/api/v1/admin/products',
      update: (id) => `/api/v1/admin/products/${id}`,
      delete: (id) => `/api/v1/admin/products/${id}`,
    },
    orders: {
      list: '/api/v1/admin/orders',
      detail: (id) => `/api/v1/admin/orders/${id}`,
      updateStatus: (id) => `/api/v1/admin/orders/${id}/status`,
    },
  },
  
  // Favorites
  favorites: {
    list: '/api/v1/favorites',
    add: (productId) => `/api/v1/favorites/${productId}`,
    remove: (productId) => `/api/v1/favorites/${productId}`,
    check: (productId) => `/api/v1/favorites/check/${productId}`,
  },
};

export { api };