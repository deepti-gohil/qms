import axios from "axios";

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000",
  withCredentials: false,
});

http.interceptors.response.use(
  (r) => r,
  (err) => {
    const msg =
      err?.response?.data?.detail ??
      err?.response?.data?.message ??
      err?.message ??
      "Request failed";
    return Promise.reject(new Error(msg));
  }
);
