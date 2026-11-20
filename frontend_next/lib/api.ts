import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: { "Content-Type": "application/json" },
});

// --- Admin session -----------------------------------------------------------
// The backend issues a signed token at login and requires it on every write
// route. It lives in sessionStorage (cleared when the tab closes).
const ADMIN_TOKEN_KEY = "orso_admin_token";
const ADMIN_FLAG_KEY = "orso_admin_auth";

export const getAdminToken = (): string | null => {
  if (typeof window === "undefined") return null;
  try { return sessionStorage.getItem(ADMIN_TOKEN_KEY); } catch { return null; }
};
export const setAdminToken = (token: string) => {
  try { sessionStorage.setItem(ADMIN_TOKEN_KEY, token); } catch { /* storage unavailable */ }
};
export const clearAdminSession = () => {
  try {
    sessionStorage.removeItem(ADMIN_TOKEN_KEY);
    sessionStorage.removeItem(ADMIN_FLAG_KEY);
  } catch { /* storage unavailable */ }
};

const handleExpiredSession = () => {
  if (!getAdminToken()) return;
  clearAdminSession();
  if (window.location.pathname.startsWith("/admin")) window.location.reload();
};

api.interceptors.request.use((config) => {
  const token = getAdminToken();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && error.config?.url !== "/admin/login") handleExpiredSession();
    return Promise.reject(error);
  }
);

// fetch() with the admin token, for the admin pages' direct calls
export const adminFetch = async (url: string, options: RequestInit = {}): Promise<Response> => {
  const token = getAdminToken();
  const headers = new Headers(options.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(url, { ...options, headers });
  if (response.status === 401) handleExpiredSession();
  return response;
};

export const getProperties = (params?: Record<string, unknown>) =>
  api.get("/properties", { params }).then((r) => r.data);

export const getProperty = (id: string) =>
  api.get(`/properties/${id}`).then((r) => r.data);

export const getCategories = () =>
  api.get("/categories").then((r) => r.data);

export const getSiteImages = () =>
  api.get("/settings/images").then((r) => r.data);

export const getBlogPosts = () =>
  api.get("/blog").then((r) => r.data);

export const getBlogPost = (slug: string) =>
  api.get(`/blog/${slug}`).then((r) => r.data);

export const getSectors = () =>
  api.get("/sectors").then((r) => r.data);

export const getSector = (slug: string) =>
  api.get(`/sectors/${slug}`).then((r) => r.data);

export const getPropertyAvailability = (
  id: string,
  fromDate: string,
  toDate: string
) =>
  api
    .get(`/properties/${id}/availability`, {
      params: { from_date: fromDate, to_date: toDate },
    })
    .then((r) => r.data);

export const getPriceQuote = (
  id: string,
  data: { property_id: string; check_in: string; check_out: string; guests: number }
) => api.post(`/properties/${id}/price-quote`, data).then((r) => r.data);

export const createBooking = (data: Record<string, unknown>) =>
  api.post("/bookings", data).then((r) => r.data);

export interface BookingSettings {
  deposit_percent: number;
  balance_due_days: number;
  cgv_version: string;
  payment_collector: string;
}

// Public booking rules (deposit %, balance due days, CGV version)
export const getBookingSettings = (): Promise<BookingSettings> =>
  api.get("/settings/booking").then((r) => r.data);

// Record the guest's acceptance of the CGV / contract before redirecting to Beds24
export const recordBookingConsent = (data: {
  property_id: string;
  check_in: string;
  check_out: string;
  guests: number;
  children: number;
  total_price: number;
  currency: string;
  deposit_percent: number;
  language: string;
  cgv_version: string;
}) => api.post("/bookings/consent", data).then((r) => r.data);

export const submitContact = (data: Record<string, unknown>) =>
  api.post("/contact", data).then((r) => r.data);

export const adminLogin = (password: string) =>
  api.post("/admin/login", { password }).then((r) => {
    if (r.data?.token) setAdminToken(r.data.token);
    return r.data;
  });

export const getAdminProperties = () =>
  api.get("/properties", { params: { include_hidden: true } }).then((r) => r.data);

export const getSyncStatus = () =>
  api.get("/sync/status").then((r) => r.data);

export const syncBeds24 = () =>
  api.post("/sync/beds24").then((r) => r.data);

export const updateSiteImages = (images: Record<string, string>) =>
  api.put("/settings/images", images).then((r) => r.data);

export const getTrendingCards = () =>
  api.get("/trending").then((r) => r.data);

export const updateTrendingCards = (cards: any[]) =>
  api.put("/trending", cards).then((r) => r.data);

export const uploadImage = async (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/upload/image", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  const data = response.data;
  if (data.url && data.url.startsWith("/api/")) {
    data.url = `${process.env.NEXT_PUBLIC_BACKEND_URL}${data.url}`;
  }
  return data;
};

export const getServicesPdf = () =>
  api.get("/settings/services-pdf").then((r) => r.data);

export const updateServicesPdf = (url: string) =>
  api.put("/settings/services-pdf", null, { params: { url } }).then((r) => r.data);

export const getPartners = () =>
  api.get("/partners").then((r) => r.data);

export const createPartner = (data: Record<string, unknown>) =>
  api.post("/partners", data).then((r) => r.data);

export const updatePartner = (id: string, data: Record<string, unknown>) =>
  api.put(`/partners/${id}`, data).then((r) => r.data);

export const deletePartner = (id: string) =>
  api.delete(`/partners/${id}`).then((r) => r.data);

export default api;
