import axios, { AxiosResponse } from 'axios';
import Cookies from 'js-cookie';
import toast from 'react-hot-toast';
import { ApiResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = Cookies.get('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response: AxiosResponse<ApiResponse>) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - remove token and redirect to login
      Cookies.remove('token');
      window.location.href = '/login';
    } else if (error.response?.data?.message) {
      toast.error(error.response.data.message);
    } else if (error.message) {
      toast.error(error.message);
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  
  register: (username: string, email: string, password: string, fullName: string) =>
    api.post('/auth/register', { username, email, password, fullName }),
  
  getMe: () => api.get('/auth/me'),
  
  updateProfile: (data: any) => api.put('/auth/profile', data),
};

// Posts API
export const postsAPI = {
  createPost: (formData: FormData) =>
    api.post('/posts', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
  
  getFeed: (page = 1, limit = 10) =>
    api.get(`/posts/feed?page=${page}&limit=${limit}`),
  
  getPost: (id: string) => api.get(`/posts/${id}`),
  
  toggleLike: (id: string) => api.put(`/posts/${id}/like`),
  
  addComment: (id: string, text: string) =>
    api.post(`/posts/${id}/comments`, { text }),
  
  deletePost: (id: string) => api.delete(`/posts/${id}`),
  
  getUserPosts: (username: string, page = 1, limit = 12) =>
    api.get(`/posts/user/${username}?page=${page}&limit=${limit}`),
};

// Users API
export const usersAPI = {
  getUserProfile: (username: string) => api.get(`/users/${username}`),
  
  toggleFollow: (userId: string) => api.put(`/users/${userId}/follow`),
  
  searchUsers: (query: string, page = 1, limit = 10) =>
    api.get(`/users/search?q=${encodeURIComponent(query)}&page=${page}&limit=${limit}`),
  
  getSuggestedUsers: (limit = 10) =>
    api.get(`/users/suggested?limit=${limit}`),
  
  updateProfilePicture: (formData: FormData) =>
    api.put('/users/profile-picture', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
  
  getUserFollowers: (username: string, page = 1, limit = 20) =>
    api.get(`/users/${username}/followers?page=${page}&limit=${limit}`),
  
  getUserFollowing: (username: string, page = 1, limit = 20) =>
    api.get(`/users/${username}/following?page=${page}&limit=${limit}`),
};

export default api;