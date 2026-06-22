import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  withCredentials: true,
})

const aiApi = axios.create({
  baseURL: '/ai',
  timeout: 60000,
  withCredentials: true,
})

// Auth
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (employeeId, password) => api.post('/auth/login', new URLSearchParams({ username: employeeId, password }), { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }),
  logout: () => api.post('/auth/logout'),
  me: () => api.get('/auth/me'),
}

// Assessment
export const assessmentAPI = {
  getQuestions: () => api.get('/assessment/questions'),
  submit: (answers) => api.post('/assessment/submit', { answers }),
}

// Progress
export const progressAPI = {
  getDashboard: () => api.get('/progress/dashboard'),
  getModules: () => api.get('/progress/modules'),
  completeModule: (moduleId) => api.post(`/progress/module/${moduleId}/complete`),
}

// Chat
export const chatAPI = {
  sendMessage: (message, sessionId = null) => api.post('/chat/message', { message, session_id: sessionId }),
  getHistory: (sessionId) => api.get(`/chat/history/${sessionId}`),
}

// Quiz
export const quizAPI = {
  generate: (moduleId) => api.get(`/quiz/generate/${moduleId}`),
  submit: (moduleId, answers) => api.post(`/quiz/submit/${moduleId}`, { answers }),
}

export default api
