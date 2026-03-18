import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

// Create axios instance with default configuration
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle common errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('access_token');
      localStorage.removeItem('user_type');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Student API endpoints
export const studentAPI = {
  register: (studentData) => api.post('/students/register', studentData),
  login: (credentials) => api.post('/students/login', credentials),
  getProfile: () => api.get('/students/profile'),
  updateProfile: (profileData) => api.put('/students/profile', profileData),
  getEnrollments: () => api.get('/enrollments/student/' + JSON.parse(localStorage.getItem('user')).StudentID),
  getCertificates: () => api.get('/certificates/student/' + JSON.parse(localStorage.getItem('user')).StudentID),
};

// Instructor API endpoints
export const instructorAPI = {
  register: (instructorData) => api.post('/instructors/register', instructorData),
  login: (credentials) => api.post('/instructors/login', credentials),
  getProfile: () => api.get('/instructors/profile'),
  updateProfile: (profileData) => api.put('/instructors/profile', profileData),
  getCourses: () => api.get('/courses/instructor/' + JSON.parse(localStorage.getItem('user')).InstructorID),
};

// Course API endpoints
export const courseAPI = {
  getAll: () => api.get('/courses/'),
  getById: (courseId) => api.get(`/courses/${courseId}`),
  create: (courseData) => api.post('/courses/', courseData),
  update: (courseId, courseData) => api.put(`/courses/${courseId}`, courseData),
  delete: (courseId) => api.delete(`/courses/${courseId}`),
  getStudentCourses: () => api.get('/courses/student/enrolled'),
};

// Module API endpoints
export const moduleAPI = {
  getByCourse: (courseId) => api.get(`/modules/course/${courseId}`),
  getById: (moduleId) => api.get(`/modules/${moduleId}`),
  create: (moduleData) => api.post('/modules/', moduleData),
  update: (moduleId, moduleData) => api.put(`/modules/${moduleId}`, moduleData),
  delete: (moduleId) => api.delete(`/modules/${moduleId}`),
};

// Lesson API endpoints
export const lessonAPI = {
  getByModule: (moduleId) => api.get(`/lessons/module/${moduleId}`),
  getById: (lessonId) => api.get(`/lessons/${lessonId}`),
  create: (lessonData) => api.post('/lessons/', lessonData),
  update: (lessonId, lessonData) => api.put(`/lessons/${lessonId}`, lessonData),
  delete: (lessonId) => api.delete(`/lessons/${lessonId}`),
};

// Enrollment API endpoints
export const enrollmentAPI = {
  enroll: (enrollmentData) => api.post('/enrollments/', enrollmentData),
  getStudentEnrollments: (studentId) => api.get(`/enrollments/student/${studentId}`),
  getCourseEnrollments: (courseId) => api.get(`/enrollments/course/${courseId}`),
  updateStatus: (studentId, courseId, status) => api.put(`/enrollments/student/${studentId}/course/${courseId}/status`, { status }),
  dropCourse: (studentId, courseId) => api.delete(`/enrollments/student/${studentId}/course/${courseId}`),
  completeCourse: (studentId, courseId) => api.post(`/enrollments/student/${studentId}/course/${courseId}/complete`),
};

// Progress API endpoints
export const progressAPI = {
  updateProgress: (studentId, lessonId, status) => api.post(`/progress/student/${studentId}/lesson/${lessonId}`, { status }),
  markLessonCompleted: (studentId, lessonId) => api.post(`/progress/student/${studentId}/lesson/${lessonId}/complete`),
  markLessonInProgress: (studentId, lessonId) => api.post(`/progress/student/${studentId}/lesson/${lessonId}/start`),
  getCourseProgress: (studentId, courseId) => api.get(`/progress/student/${studentId}/course/${courseId}`),
  getProgressSummary: (studentId, courseId) => api.get(`/progress/student/${studentId}/course/${courseId}/summary`),
  getLessonStatus: (studentId, lessonId) => api.get(`/progress/student/${studentId}/lesson/${lessonId}/status`),
  isCourseCompleted: (studentId, courseId) => api.get(`/progress/student/${studentId}/course/${courseId}/completed`),
};

// Certificate API endpoints
export const certificateAPI = {
  generate: (certificateData) => api.post('/certificates/', certificateData),
  getStudentCertificates: (studentId) => api.get(`/certificates/student/${studentId}`),
  getCourseCertificates: (courseId) => api.get(`/certificates/course/${courseId}`),
  getById: (certificateId) => api.get(`/certificates/${certificateId}`),
  getStudentCourseCertificate: (studentId, courseId) => api.get(`/certificates/student/${studentId}/course/${courseId}`),
  download: (certificateId) => api.get(`/certificates/${certificateId}/download`),
};

export default api;
