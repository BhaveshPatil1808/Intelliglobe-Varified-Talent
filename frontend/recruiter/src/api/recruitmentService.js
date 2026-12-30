import apiClient from "./apiClient";

export const recruitmentService = {
  async getMatches(jobId) {
    const response = await apiClient.get(
      `/api/recruitment/jobs/${jobId}/matches`
    );
    return response.data;
  },

  async shortlist(payload) {
    const response = await apiClient.post(
      "/api/recruitment/shortlist",
      payload
    );
    return response.data;
  },

  async getShortlist(jobId) {
    const response = await apiClient.get(
      `/api/recruitment/jobs/${jobId}/shortlist`
    );
    return response.data;
  },

  async updateStage(payload) {
    const response = await apiClient.patch(
      "/api/recruitment/stage",
      payload
    );
    return response.data;
  },

  async getPipeline(jobId) {
    const response = await apiClient.get(
      `/api/recruitment/jobs/${jobId}/pipeline`
    );
    return response.data;
  },
};