
import apiClient from "./apiClient";

const TOKEN_KEY = "recruiter_access_token";

export const authService = {
  async register(payload) {
    const response = await apiClient.post("/api/auth/register", payload);

    if (response.data.access_token) {
      sessionStorage.setItem(TOKEN_KEY, response.data.access_token);
    }

    return response.data;
  },

  async login(payload) {
    const response = await apiClient.post("/api/auth/login", payload);

    if (response.data.access_token) {
      sessionStorage.setItem(TOKEN_KEY, response.data.access_token);
    }

    return response.data;
  },

  async refreshSession() {
    const response = await apiClient.post("/api/auth/refresh", {});

    if (response.data.access_token) {
      sessionStorage.setItem(TOKEN_KEY, response.data.access_token);
    }

    return response.data;
  },

  async getMe() {
    const response = await apiClient.get("/api/auth/me");
    return response.data;
  },

  async logout() {
    try {
      await apiClient.post("/api/auth/logout", {});
    } finally {
      sessionStorage.removeItem(TOKEN_KEY);
    }
  },

  clearLocalSession() {
    sessionStorage.removeItem(TOKEN_KEY);
  },

  getToken() {
    return sessionStorage.getItem(TOKEN_KEY);
  },
};
