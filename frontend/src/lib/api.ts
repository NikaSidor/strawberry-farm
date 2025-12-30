import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

// API endpoints
export const productsAPI = {
  getAll: (params?: any) => api.get('/products/products/', { params }),
  getBySlug: (slug: string) => api.get(`/products/products/${slug}/`),
  calculatePrice: (data: any) => api.post('/products/products/calculate_price/', data),
  addReview: (slug: string, data: any) => api.post(`/products/products/${slug}/add_review/`, data),
}

export const subscriptionsAPI = {
  getPlans: () => api.get('/subscriptions/plans/'),
  getMy: () => api.get('/subscriptions/'),
  create: (data: any) => api.post('/subscriptions/', data),
  pause: (id: number) => api.post(`/subscriptions/${id}/pause/`),
  resume: (id: number) => api.post(`/subscriptions/${id}/resume/`),
  cancel: (id: number) => api.post(`/subscriptions/${id}/cancel/`),
  skipNext: (id: number) => api.post(`/subscriptions/${id}/skip_next_delivery/`),
}

export const toursAPI = {
  getAll: () => api.get('/tours/tours/'),
  getById: (id: number) => api.get(`/tours/tours/${id}/`),
  getAvailability: (id: number, startDate?: string) => 
    api.get(`/tours/tours/${id}/availability/`, { params: { start_date: startDate } }),
  createBooking: (data: any) => api.post('/tours/bookings/', data),
  getMyBookings: () => api.get('/tours/bookings/'),
  cancelBooking: (id: number) => api.post(`/tours/bookings/${id}/cancel/`),
}

export const blogAPI = {
  getPosts: (params?: any) => api.get('/blog/posts/', { params }),
  getBySlug: (slug: string) => api.get(`/blog/posts/${slug}/`),
  getByTag: (tag: string) => api.get('/blog/posts/by_tag/', { params: { tag } }),
  getRecipes: () => api.get('/blog/posts/recipes/'),
  getFeatured: () => api.get('/blog/posts/featured/'),
}

export const cartAPI = {
  get: () => api.get('/orders/cart/'),
  addItem: (data: any) => api.post('/orders/cart/add_item/', data),
  updateItem: (data: any) => api.post('/orders/cart/update_item/', data),
  removeItem: (data: any) => api.post('/orders/cart/remove_item/', data),
  clear: () => api.post('/orders/cart/clear/'),
}

export const ordersAPI = {
  getAll: () => api.get('/orders/orders/'),
  create: (data: any) => api.post('/orders/orders/', data),
  cancel: (id: number) => api.post(`/orders/orders/${id}/cancel/`),
}

export const paymentsAPI = {
  createIntent: (data: any) => api.post('/payments/create_payment_intent/', data),
  webhook: (data: any) => api.post('/payments/webhook/', data),
}

export const authAPI = {
  login: (credentials: any) => api.post('/users/auth/login/', credentials),
  register: (data: any) => api.post('/users/auth/register/', data),
  logout: () => api.post('/users/auth/logout/'),
  getMe: () => api.get('/users/me/'),
}

export const b2bAPI = {
  getClients: () => api.get('/crm/clients/'),
  getClientDetails: (id: number) => api.get(`/crm/clients/${id}/`),
  getOrderHistory: (id: number) => api.get(`/crm/clients/${id}/order_history/`),
  addNote: (id: number, data: any) => api.post(`/crm/clients/${id}/add_note/`, data),
  getNotes: (id: number) => api.get(`/crm/clients/${id}/notes/`),
}

