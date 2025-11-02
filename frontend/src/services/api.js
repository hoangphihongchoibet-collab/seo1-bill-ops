import axios from 'axios';
import { API_URL } from '../utils/constants';

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle 401 and 422 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const path = window.location.pathname;

    // Handle JWT authentication errors (but not login failures)
    // Only clear token if we're already logged in (not on login page)
    // and getting 401/422 from protected endpoints
    if ((status === 401 || status === 422) && path !== '/login') {
      // Check if this is a JWT error (not a login credential error)
      const errorMsg = error.response?.data?.error || '';
      const isJWTError = errorMsg.includes('token') || errorMsg.includes('Token');

      if (isJWTError || status === 422) {
        // Token expired, invalid, or malformed
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

export default api;