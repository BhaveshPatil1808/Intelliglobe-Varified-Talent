import apiClient from "./apiClient";

export const jobService = {
  async getAll() {
    const response = await apiClient.get("/api/jobs");
    return response.data;
  },

  async getById(jobId) {
    const response = await apiClient.get(`/api/jobs/${jobId}`);
    return response.data;
  },

  async create(payload) {
    const response = await apiClient.post("/api/jobs", payload);
    return response.data;
  },

  async update(jobId, payload) {
    const response = await apiClient.put(`/api/jobs/${jobId}`, payload);
    return response.data;
  },

  async close(jobId) {
    const response = await apiClient.patch(`/api/jobs/${jobId}/close`);
    return response.data;
  },

  async count() {
    const response = await apiClient.get("/api/jobs/count");
    return response.data;
  },
};