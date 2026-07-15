const fallbackApiBaseUrl = "http://localhost:5000/api/v1";
const fallbackSseUrl = "http://localhost:5000/api/v1/ai/chat/stream";

export const environment = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? fallbackApiBaseUrl,
  sseUrl: import.meta.env.VITE_SSE_URL ?? fallbackSseUrl
};
