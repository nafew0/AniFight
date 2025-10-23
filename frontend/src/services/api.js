import axios from 'axios';

// API base URL - configure based on environment
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,
});

// API endpoints
export const api = {
  // Templates
  getTemplates: () => apiClient.get('/api/templates/'),

  // Anime
  getAnime: () => apiClient.get('/api/anime/'),

  // Characters
  getCharacters: (animeIds) => {
    const params = animeIds?.length ? `?anime_ids=${animeIds.join(',')}` : '';
    return apiClient.get(`/api/characters/${params}`);
  },

  // Draw
  drawCharacter: (remainingCharacterIds, seed = null) => {
    return apiClient.post('/api/draw/', {
      remainingCharacterIds,
      seed,
    });
  },

  // Score (optional)
  calculateScore: (leftAssignments, rightAssignments, templateId) => {
    return apiClient.post('/api/score/', {
      leftAssignments,
      rightAssignments,
      templateId,
    });
  },
};

export default api;
