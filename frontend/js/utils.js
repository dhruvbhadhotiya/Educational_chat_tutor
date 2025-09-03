/**
 * Utility functions for the Educational Chat Tutor frontend
 */

// Configuration
const CONFIG = {
    API_BASE_URL: window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
        ? 'http://localhost:5000/api' 
        : 'https://ai-tutor-backend.onrender.com/api',
    TOAST_DURATION: 5000,
    TYPING_DELAY: 100,
    MAX_RETRIES: 3,
    RETRY_DELAY: 1000
};

// Local Storage Keys
const STORAGE_KEYS = {
    ACCESS_TOKEN: 'tutor_access_token',
    REFRESH_TOKEN: 'tutor_refresh_token', 
    USER_PROFILE: 'tutor_user_profile',
    CURRENT_SESSION: 'tutor_current_session',
    CHAT_HISTORY: 'tutor_chat_history'
};

/**
 * Utility class for common operations
 */
class Utils {
    
    /**
     * Make an HTTP request with automatic retry logic
     * @param {string} url - The URL to fetch
     * @param {Object} options - Fetch options
     * @param {number} retries - Number of retries remaining
     * @returns {Promise<Response>}
     */
    static async fetchWithRetry(url, options = {}, retries = CONFIG.MAX_RETRIES) {
        try {
            const response = await fetch(url, {
                ...options,
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                }
            });
            
            // If unauthorized, try to refresh token
            if (response.status === 401) {
                const refreshed = await this.refreshAuthToken();
                if (refreshed) {
                    // Retry with new token
                    const token = this.getToken();
                    return fetch(url, {
                        ...options,
                        headers: {
                            ...options.headers,
                            'Authorization': token ? `Bearer ${token}` : undefined
                        }
                    });
                }
            }
            
            return response;
            
        } catch (error) {
            if (retries > 0) {
                console.warn(`Request failed, retrying... (${retries} retries left)`);
                await this.sleep(CONFIG.RETRY_DELAY);
                return this.fetchWithRetry(url, options, retries - 1);
            }
            throw error;
        }
    }
    
    /**
     * Get authentication token from localStorage
     * @returns {string|null}
     */
    static getToken() {
        return localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    }
    
    /**
     * Set authentication token in localStorage
     * @param {string} token 
     */
    static setToken(token) {
        if (token) {
            localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, token);
        } else {
            localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
        }
    }
    
    /**
     * Get refresh token from localStorage
     * @returns {string|null}
     */
    static getRefreshToken() {
        return localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);
    }
    
    /**
     * Set refresh token in localStorage
     * @param {string} token 
     */
    static setRefreshToken(token) {
        if (token) {
            localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, token);
        } else {
            localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
        }
    }
    
    /**
     * Attempt to refresh the authentication token
     * @returns {Promise<boolean>}
     */
    static async refreshAuthToken() {
        const refreshToken = this.getRefreshToken();
        if (!refreshToken) return false;
        
        try {
            const response = await fetch(`${CONFIG.API_BASE_URL}/auth/refresh-token`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${refreshToken}`
                }
            });
            
            if (response.ok) {
                const data = await response.json();
                this.setToken(data.access_token);
                return true;
            }
        } catch (error) {
            console.error('Token refresh failed:', error);
        }
        
        // Clear invalid tokens
        this.clearAuth();
        return false;
    }
    
    /**
     * Clear authentication data
     */
    static clearAuth() {
        localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
        localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
        localStorage.removeItem(STORAGE_KEYS.USER_PROFILE);
    }
    
    /**
     * Check if user is authenticated
     * @returns {boolean}
     */
    static isAuthenticated() {
        return !!this.getToken();
    }
    
    /**
     * Get user profile from localStorage
     * @returns {Object|null}
     */
    static getUserProfile() {
        const profile = localStorage.getItem(STORAGE_KEYS.USER_PROFILE);
        return profile ? JSON.parse(profile) : null;
    }
    
    /**
     * Set user profile in localStorage
     * @param {Object} profile 
     */
    static setUserProfile(profile) {
        if (profile) {
            localStorage.setItem(STORAGE_KEYS.USER_PROFILE, JSON.stringify(profile));
        } else {
            localStorage.removeItem(STORAGE_KEYS.USER_PROFILE);
        }
    }
    
    /**
     * Format time duration
     * @param {number} minutes 
     * @returns {string}
     */
    static formatDuration(minutes) {
        if (minutes < 60) {
            return `${minutes}m`;
        } else if (minutes < 1440) {
            const hours = Math.floor(minutes / 60);
            const mins = minutes % 60;
            return mins > 0 ? `${hours}h ${mins}m` : `${hours}h`;
        } else {
            const days = Math.floor(minutes / 1440);
            const hours = Math.floor((minutes % 1440) / 60);
            return hours > 0 ? `${days}d ${hours}h` : `${days}d`;
        }
    }
    
    /**
     * Format date relative to now
     * @param {string|Date} date 
     * @returns {string}
     */
    static formatRelativeDate(date) {
        const now = new Date();
        const target = new Date(date);
        const diffMs = now - target;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);
        
        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        if (diffDays < 7) return `${diffDays}d ago`;
        
        return target.toLocaleDateString();
    }
    
    /**
     * Debounce function calls
     * @param {Function} func 
     * @param {number} wait 
     * @returns {Function}
     */
    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    /**
     * Throttle function calls
     * @param {Function} func 
     * @param {number} wait 
     * @returns {Function}
     */
    static throttle(func, wait) {
        let inThrottle;
        return function executedFunction(...args) {
            if (!inThrottle) {
                func.apply(this, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, wait);
            }
        };
    }
    
    /**
     * Sleep for specified duration
     * @param {number} ms 
     * @returns {Promise}
     */
    static sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    
    /**
     * Generate a unique ID
     * @returns {string}
     */
    static generateId() {
        return Date.now().toString(36) + Math.random().toString(36).substr(2);
    }
    
    /**
     * Validate email format
     * @param {string} email 
     * @returns {boolean}
     */
    static isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }
    
    /**
     * Escape HTML to prevent XSS
     * @param {string} text 
     * @returns {string}
     */
    static escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    /**
     * Parse markdown-like text for basic formatting
     * @param {string} text 
     * @returns {string}
     */
    static parseMarkdown(text) {
        return text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/`(.*?)`/g, '<code>$1</code>')
            .replace(/\n/g, '<br>');
    }
    
    /**
     * Copy text to clipboard
     * @param {string} text 
     * @returns {Promise<boolean>}
     */
    static async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            return true;
        } catch (error) {
            // Fallback for older browsers
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            const success = document.execCommand('copy');
            document.body.removeChild(textArea);
            return success;
        }
    }
    
    /**
     * Format number with thousands separators
     * @param {number} num 
     * @returns {string}
     */
    static formatNumber(num) {
        return new Intl.NumberFormat().format(num);
    }
    
    /**
     * Get initials from a name
     * @param {string} name 
     * @returns {string}
     */
    static getInitials(name) {
        return name
            .split(' ')
            .map(word => word.charAt(0).toUpperCase())
            .join('')
            .substring(0, 2);
    }
    
    /**
     * Smooth scroll to element
     * @param {HTMLElement|string} element 
     * @param {Object} options 
     */
    static scrollToElement(element, options = {}) {
        const target = typeof element === 'string' ? document.querySelector(element) : element;
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'center',
                ...options
            });
        }
    }
    
    /**
     * Get query parameter value
     * @param {string} name 
     * @returns {string|null}
     */
    static getQueryParam(name) {
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get(name);
    }
    
    /**
     * Set query parameter
     * @param {string} name 
     * @param {string} value 
     */
    static setQueryParam(name, value) {
        const url = new URL(window.location);
        url.searchParams.set(name, value);
        window.history.replaceState({}, '', url);
    }
    
    /**
     * Remove query parameter
     * @param {string} name 
     */
    static removeQueryParam(name) {
        const url = new URL(window.location);
        url.searchParams.delete(name);
        window.history.replaceState({}, '', url);
    }
    
    /**
     * Show success message
     * @param {string} message 
     */
    static showSuccess(message) {
        Toast.success(message);
    }
    
    /**
     * Show error message
     * @param {string} message 
     */
    static showError(message) {
        Toast.error(message);
    }
    
    /**
     * Show warning message
     * @param {string} message 
     */
    static showWarning(message) {
        Toast.warning(message);
    }
    
    /**
     * Show info message
     * @param {string} message 
     */
    static showInfo(message) {
        Toast.info(message);
    }
}

/**
 * Toast notification system
 */
class Toast {
    static container = null;
    
    static init() {
        if (!this.container) {
            this.container = document.getElementById('toastContainer');
        }
    }
    
    /**
     * Show a toast notification
     * @param {string} message 
     * @param {string} type - success, error, warning, info
     * @param {number} duration 
     */
    static show(message, type = 'success', duration = CONFIG.TOAST_DURATION) {
        this.init();
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div class="toast-header">
                <span class="toast-title">${this.getTypeTitle(type)}</span>
                <button class="toast-close" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
            <div class="toast-message">${message}</div>
            <div class="toast-progress"></div>
        `;
        
        this.container.appendChild(toast);
        
        // Auto remove after duration
        setTimeout(() => {
            if (toast.parentElement) {
                toast.remove();
            }
        }, duration);
    }
    
    static getTypeTitle(type) {
        const titles = {
            success: 'Success',
            error: 'Error',
            warning: 'Warning',
            info: 'Info'
        };
        return titles[type] || 'Notification';
    }
    
    static success(message, duration) {
        this.show(message, 'success', duration);
    }
    
    static error(message, duration) {
        this.show(message, 'error', duration);
    }
    
    static warning(message, duration) {
        this.show(message, 'warning', duration);
    }
    
    static info(message, duration) {
        this.show(message, 'info', duration);
    }
}

/**
 * Loading overlay utility
 */
class Loading {
    static overlay = null;
    
    static init() {
        if (!this.overlay) {
            this.overlay = document.getElementById('loadingOverlay');
        }
    }
    
    static show(message = 'Loading...') {
        this.init();
        if (this.overlay) {
            this.overlay.querySelector('p').textContent = message;
            this.overlay.classList.add('active');
        }
    }
    
    static hide() {
        this.init();
        if (this.overlay) {
            this.overlay.classList.remove('active');
        }
    }
}

// Auto-resize textarea
function autoResizeTextarea(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
}

// Initialize utilities when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Auto-resize textareas
    document.querySelectorAll('textarea').forEach(textarea => {
        textarea.addEventListener('input', () => autoResizeTextarea(textarea));
    });
});

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Utils, Toast, Loading, CONFIG, STORAGE_KEYS };
}
