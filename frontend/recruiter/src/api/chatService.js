import apiClient from "./apiClient";

export const chatService = {
  async sendMessage(message, threadId = null) {
    const response = await apiClient.post("/api/chat", {
      message,
      thread_id: threadId,
    });

    return response.data;
  },
};