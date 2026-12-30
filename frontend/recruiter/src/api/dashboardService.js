import apiClient from "./apiClient";

export const dashboardService = {
  async getSummary() {
    const response = await apiClient.get("/api/dashboard/summary");
    return response.data;
  },
};