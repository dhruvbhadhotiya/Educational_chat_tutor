/**
 * API client for Educational Chat Tutor backend
 */

class API {
    static baseUrl = CONFIG.API_BASE_URL;
    
    /**
     * Make an authenticated request
     * @param {string} endpoint 
     * @param {Object} options 
     * @returns {Promise<Object>}
     */
    static async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const token = Utils.getToken();
        
        const requestOptions = {
            headers: {
                'Content-Type': 'application/json',
                ...(token && { 'Authorization': `Bearer ${token}` }),
                ...options.headers
            },
            ...options
        };
        
        try {
            const response = await Utils.fetchWithRetry(url, requestOptions);
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                
                // Handle specific error cases
                if (response.status === 400) {
                    if (errorData.message && errorData.message.includes('Email already registered')) {
                        throw new Error('This email is already registered. Please use a different email or try logging in.');
                    } else if (errorData.message && errorData.message.includes('Username already exists')) {
                        throw new Error('This username is already taken. Please choose a different username.');
                    } else {
                        throw new Error(errorData.message || 'Invalid request. Please check your input.');
                    }
                } else if (response.status === 401) {
                    if (endpoint.includes('/auth/login')) {
                        throw new Error('Invalid email or password. Please check your credentials and try again.');
                    } else {
                        throw new Error('Authentication required. Please log in again.');
                    }
                } else if (response.status === 422) {
                    const validationErrors = errorData.message || 'Validation failed';
                    throw new Error(validationErrors);
                } else {
                    throw new Error(errorData.message || `Server error (${response.status}). Please try again.`);
                }
            }
            
            return await response.json();
            
        } catch (error) {
            console.error(`API request failed: ${endpoint}`, error);
            throw error;
        }
    }
    
    /**
     * GET request
     * @param {string} endpoint 
     * @param {Object} options 
     */
    static async get(endpoint, options = {}) {
        return this.request(endpoint, { method: 'GET', ...options });
    }
    
    /**
     * POST request
     * @param {string} endpoint 
     * @param {Object} data 
     * @param {Object} options 
     */
    static async post(endpoint, data = {}, options = {}) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data),
            ...options
        });
    }
    
    /**
     * PUT request
     * @param {string} endpoint 
     * @param {Object} data 
     * @param {Object} options 
     */
    static async put(endpoint, data = {}, options = {}) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data),
            ...options
        });
    }
    
    /**
     * DELETE request
     * @param {string} endpoint 
     * @param {Object} options 
     */
    static async delete(endpoint, options = {}) {
        return this.request(endpoint, { method: 'DELETE', ...options });
    }
    
    // Authentication endpoints
    
    /**
     * User registration
     * @param {Object} userData 
     */
    static async register(userData) {
        return this.post('/auth/register', userData);
    }
    
    /**
     * User login
     * @param {Object} credentials 
     */
    static async login(credentials) {
        return this.post('/auth/login', credentials);
    }
    
    /**
     * User logout
     */
    static async logout() {
        return this.post('/auth/logout');
    }
    
    /**
     * Refresh authentication token
     */
    static async refreshToken() {
        const refreshToken = Utils.getRefreshToken();
        if (!refreshToken) {
            throw new Error('No refresh token available');
        }
        
        return this.post('/auth/refresh-token', {}, {
            headers: {
                'Authorization': `Bearer ${refreshToken}`
            }
        });
    }
    
    /**
     * Verify current token
     */
    static async verifyToken() {
        return this.get('/auth/verify-token');
    }
    
    // User Profile endpoints
    
    /**
     * Get user profile
     */
    static async getUserProfile() {
        try {
            const response = await this.get('/profile');
            if (response.success && response.profile) {
                return response.profile;
            } else {
                console.error('Profile response invalid:', response);
                return null;
            }
        } catch (error) {
            console.error('Failed to get user profile:', error);
            return null;
        }
    }
    
    /**
     * Update user profile
     * @param {Object} profileData 
     */
    static async updateUserProfile(profileData) {
        return this.put('/profile', profileData);
    }
    
    /**
     * Get user progress
     */
    static async getUserProgress() {
        const response = await this.get('/profile/progress');
        return response.progress;
    }
    
    /**
     * Get user analytics
     */
    static async getUserAnalytics() {
        const response = await this.get('/profile/analytics');
        return response.analytics;
    }
    
    /**
     * Update learning style
     * @param {string} learningStyle 
     */
    static async updateLearningStyle(learningStyle) {
        return this.put('/profile/learning-style', { learning_style: learningStyle });
    }
    
    // Course endpoints
    
    /**
     * Get all courses
     * @param {Object} params 
     */
    static async getCourses(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = queryString ? `/courses?${queryString}` : '/courses';
        return this.get(endpoint);
    }
    
    /**
     * Get course by ID
     * @param {number} courseId 
     */
    static async getCourse(courseId) {
        const response = await this.get(`/courses/${courseId}`);
        return response.course;
    }
    
    /**
     * Enroll in a course
     * @param {number} courseId 
     */
    static async enrollInCourse(courseId) {
        return this.post(`/courses/${courseId}/enroll`);
    }
    
    /**
     * Get enrolled courses
     */
    static async getEnrolledCourses() {
        const response = await this.get('/courses/enrolled');
        return response.enrolled_courses;
    }
    
    /**
     * Get course progress
     * @param {number} courseId 
     */
    static async getCourseProgress(courseId) {
        const response = await this.get(`/courses/${courseId}/progress`);
        return response.progress;
    }
    
    /**
     * Get course recommendations
     */
    static async getCourseRecommendations() {
        const response = await this.get('/courses/recommendations');
        return response.recommendations;
    }
    
    /**
     * Get available subjects
     */
    static async getSubjects() {
        const response = await this.get('/courses/subjects');
        return response.subjects;
    }
    
    // Tutoring endpoints
    
    /**
     * Start a new tutoring session
     * @param {Object} sessionData 
     */
    static async startTutoringSession(sessionData) {
        return this.post('/tutor/session/start', sessionData);
    }
    
    /**
     * Resume a tutoring session
     */
    static async resumeTutoringSession() {
        return this.post('/tutor/session/resume');
    }
    
    /**
     * Get session history
     * @param {string} sessionId 
     */
    static async getSessionHistory(sessionId) {
        const response = await this.get(`/tutor/session/${sessionId}/history`);
        return response.history;
    }
    
    /**
     * Send a chat message to the tutor
     * @param {Object} messageData 
     */
    static async sendChatMessage(messageData) {
        return this.post('/tutor/chat', messageData);
    }
    
    /**
     * Get session context
     * @param {string} sessionId 
     */
    static async getSessionContext(sessionId) {
        const response = await this.get(`/tutor/session/${sessionId}/context`);
        return response.context;
    }
    
    // Quiz endpoints (for future implementation)
    
    /**
     * Generate a quiz
     * @param {Object} quizData 
     */
    static async generateQuiz(quizData) {
        return this.post('/quiz/generate', quizData);
    }
    
    /**
     * Submit quiz answers
     * @param {Object} submissionData 
     */
    static async submitQuiz(submissionData) {
        return this.post('/quiz/submit', submissionData);
    }
    
    /**
     * Get quiz results
     * @param {string} quizId 
     */
    static async getQuizResults(quizId) {
        const response = await this.get(`/quiz/results/${quizId}`);
        return response.results;
    }
    
    /**
     * Get quiz history
     */
    static async getQuizHistory() {
        const response = await this.get('/quiz/history');
        return response.history;
    }
    
    // Health and status endpoints
    
    /**
     * Check API health
     */
    static async checkHealth() {
        try {
            const response = await fetch(`${this.baseUrl}/health`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            if (response.ok) {
                return await response.json();
            } else {
                throw new Error(`Health check failed: ${response.status}`);
            }
        } catch (error) {
            console.error('Health check failed:', error);
            throw error;
        }
    }
}

/**
 * API Cache for storing frequently accessed data
 */
class APICache {
    static cache = new Map();
    static defaultTTL = 5 * 60 * 1000; // 5 minutes
    
    /**
     * Get item from cache
     * @param {string} key 
     * @returns {any|null}
     */
    static get(key) {
        const item = this.cache.get(key);
        
        if (!item) return null;
        
        if (Date.now() > item.expiry) {
            this.cache.delete(key);
            return null;
        }
        
        return item.data;
    }
    
    /**
     * Set item in cache
     * @param {string} key 
     * @param {any} data 
     * @param {number} ttl - Time to live in milliseconds
     */
    static set(key, data, ttl = this.defaultTTL) {
        this.cache.set(key, {
            data,
            expiry: Date.now() + ttl
        });
    }
    
    /**
     * Remove item from cache
     * @param {string} key 
     */
    static remove(key) {
        this.cache.delete(key);
    }
    
    /**
     * Clear all cache
     */
    static clear() {
        this.cache.clear();
    }
    
    /**
     * Clean expired items
     */
    static cleanup() {
        const now = Date.now();
        
        for (const [key, item] of this.cache.entries()) {
            if (now > item.expiry) {
                this.cache.delete(key);
            }
        }
    }
}

/**
 * Cached API requests for better performance
 */
class CachedAPI extends API {
    
    /**
     * Get courses with caching
     * @param {Object} params 
     */
    static async getCourses(params = {}) {
        const cacheKey = `courses-${JSON.stringify(params)}`;
        let cached = APICache.get(cacheKey);
        
        if (cached) {
            return cached;
        }
        
        const result = await super.getCourses(params);
        APICache.set(cacheKey, result, 10 * 60 * 1000); // 10 minutes
        
        return result;
    }
    
    /**
     * Get course with caching
     * @param {number} courseId 
     */
    static async getCourse(courseId) {
        const cacheKey = `course-${courseId}`;
        let cached = APICache.get(cacheKey);
        
        if (cached) {
            return cached;
        }
        
        const result = await super.getCourse(courseId);
        APICache.set(cacheKey, result, 15 * 60 * 1000); // 15 minutes
        
        return result;
    }
    
    /**
     * Get user profile with caching
     */
    static async getUserProfile() {
        const cacheKey = 'user-profile';
        let cached = APICache.get(cacheKey);
        
        if (cached) {
            return cached;
        }
        
        const result = await super.getUserProfile();
        if (result) {
            APICache.set(cacheKey, result, 30 * 60 * 1000); // 30 minutes
        }
        
        return result;
    }
    
    /**
     * Update user profile and invalidate cache
     * @param {Object} profileData 
     */
    static async updateUserProfile(profileData) {
        const result = await super.updateUserProfile(profileData);
        
        // Invalidate cache
        APICache.remove('user-profile');
        APICache.remove('user-progress');
        APICache.remove('user-analytics');
        
        return result;
    }
}

// Use cached API by default
window.API = CachedAPI;

// Periodic cache cleanup
setInterval(() => {
    APICache.cleanup();
}, 5 * 60 * 1000); // Every 5 minutes

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { API, APICache };
}
