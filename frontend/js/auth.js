/**
 * Authentication module for Educational Chat Tutor
 */

class Auth {
    static modal = null;
    static currentForm = 'login';
    
    /**
     * Initialize authentication module
     */
    static init() {
        this.modal = document.getElementById('authModal');
        this.setupEventListeners();
    }
    
    /**
     * Setup authentication event listeners
     */
    static setupEventListeners() {
        // Modal close handlers
        const closeModal = document.getElementById('closeAuthModal');
        if (closeModal) {
            closeModal.addEventListener('click', () => this.hideModal());
        }
        
        // Click outside modal to close
        if (this.modal) {
            this.modal.addEventListener('click', (e) => {
                if (e.target === this.modal) {
                    this.hideModal();
                }
            });
        }
        
        // Form switch handlers
        const showSignupLink = document.getElementById('showSignup');
        const showLoginLink = document.getElementById('showLogin');
        
        if (showSignupLink) {
            showSignupLink.addEventListener('click', (e) => {
                e.preventDefault();
                this.showSignupForm();
            });
        }
        
        if (showLoginLink) {
            showLoginLink.addEventListener('click', (e) => {
                e.preventDefault();
                this.showLoginForm();
            });
        }
        
        // Form submission handlers
        const loginForm = document.getElementById('loginForm');
        const signupForm = document.getElementById('signupForm');
        
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }
        
        if (signupForm) {
            signupForm.addEventListener('submit', (e) => this.handleSignup(e));
        }
        
        // Escape key to close modal
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.modal && this.modal.classList.contains('active')) {
                this.hideModal();
            }
        });
    }
    
    /**
     * Show login modal
     */
    static showLoginModal() {
        this.showModal();
        this.showLoginForm();
    }
    
    /**
     * Show signup modal
     */
    static showSignupModal() {
        this.showModal();
        this.showSignupForm();
    }
    
    /**
     * Show authentication modal
     */
    static showModal() {
        if (this.modal) {
            this.modal.classList.add('active');
            document.body.style.overflow = 'hidden';
            
            // Focus first input
            setTimeout(() => {
                const firstInput = this.modal.querySelector('input:not([type="hidden"])');
                if (firstInput) firstInput.focus();
            }, 100);
        }
    }
    
    /**
     * Hide authentication modal
     */
    static hideModal() {
        if (this.modal) {
            this.modal.classList.remove('active');
            document.body.style.overflow = '';
            this.clearForms();
        }
    }
    
    /**
     * Show login form
     */
    static showLoginForm() {
        this.currentForm = 'login';
        this.updateModalTitle('Login');
        this.showForm('loginForm');
        this.hideForm('signupForm');
    }
    
    /**
     * Show signup form
     */
    static showSignupForm() {
        this.currentForm = 'signup';
        this.updateModalTitle('Sign Up');
        this.showForm('signupForm');
        this.hideForm('loginForm');
    }
    
    /**
     * Update modal title
     * @param {string} title 
     */
    static updateModalTitle(title) {
        const modalTitle = document.getElementById('authModalTitle');
        if (modalTitle) {
            modalTitle.textContent = title;
        }
    }
    
    /**
     * Show form by ID
     * @param {string} formId 
     */
    static showForm(formId) {
        const form = document.getElementById(formId);
        if (form) {
            form.style.display = 'flex';
        }
    }
    
    /**
     * Hide form by ID
     * @param {string} formId 
     */
    static hideForm(formId) {
        const form = document.getElementById(formId);
        if (form) {
            form.style.display = 'none';
        }
    }
    
    /**
     * Clear all form data
     */
    static clearForms() {
        const forms = ['loginForm', 'signupForm'];
        forms.forEach(formId => {
            const form = document.getElementById(formId);
            if (form) {
                form.reset();
                this.clearFormErrors(form);
            }
        });
    }
    
    /**
     * Handle login form submission
     * @param {Event} e 
     */
    static async handleLogin(e) {
        e.preventDefault();
        
        const form = e.target;
        const formData = new FormData(form);
        const data = {
            email: formData.get('email') || document.getElementById('loginEmail').value,
            password: formData.get('password') || document.getElementById('loginPassword').value
        };
        
        // Validate form
        if (!this.validateLoginForm(data)) {
            return;
        }
        
        try {
            Loading.show('Logging in...');
            this.setFormDisabled(form, true);
            
            const response = await API.login(data);
            
            if (response.success) {
                // Store tokens
                Utils.setToken(response.data.access_token);
                Utils.setRefreshToken(response.data.refresh_token);
                
                // Small delay to ensure token is stored
                await new Promise(resolve => setTimeout(resolve, 100));
                
                // Get user profile
                const profile = await API.getUserProfile();
                
                if (profile) {
                    // Update app state
                    this.handleAuthSuccess(profile);
                    
                    Toast.success(`Welcome back, ${profile.username}!`);
                    this.hideModal();
                } else {
                    // Profile retrieval failed, but login was successful
                    Toast.warning('Login successful, but profile could not be loaded. Please refresh the page.');
                    this.hideModal();
                }
                
            } else {
                this.showFormError(form, response.message || 'Login failed');
            }
            
        } catch (error) {
            console.error('Login error:', error);
            let errorMessage = 'Login failed. Please try again.';
            
            if (error.message.includes('Invalid email or password')) {
                errorMessage = 'Invalid email or password. Please check your credentials.';
            } else if (error.message.includes('already registered')) {
                errorMessage = 'This email is already registered. Please try logging in instead.';
            } else if (error.message.includes('Server error')) {
                errorMessage = 'Server is temporarily unavailable. Please try again later.';
            } else {
                errorMessage = error.message || errorMessage;
            }
            
            this.showFormError(form, errorMessage);
        } finally {
            Loading.hide();
            this.setFormDisabled(form, false);
        }
    }
    
    /**
     * Handle signup form submission
     * @param {Event} e 
     */
    static async handleSignup(e) {
        e.preventDefault();
        
        const form = e.target;
        const formData = new FormData(form);
        const data = {
            username: formData.get('username') || document.getElementById('signupUsername').value,
            email: formData.get('email') || document.getElementById('signupEmail').value,
            password: formData.get('password') || document.getElementById('signupPassword').value
        };
        
        // Validate form
        if (!this.validateSignupForm(data)) {
            return;
        }
        
        try {
            Loading.show('Creating account...');
            this.setFormDisabled(form, true);
            
            const response = await API.register(data);
            
            if (response.success) {
                // Auto login after successful registration
                const loginResponse = await API.login({
                    email: data.email,
                    password: data.password
                });
                
                if (loginResponse.success) {
                    // Store tokens
                    Utils.setToken(loginResponse.data.access_token);
                    Utils.setRefreshToken(loginResponse.data.refresh_token);
                    
                    // Small delay to ensure token is stored
                    await new Promise(resolve => setTimeout(resolve, 100));
                    
                    // Get user profile
                    const profile = await API.getUserProfile();
                    
                    if (profile) {
                        // Update app state
                        this.handleAuthSuccess(profile);
                        
                        Toast.success(`Welcome to AI Tutor, ${profile.username}!`);
                        this.hideModal();
                        
                        // Show onboarding hint
                        setTimeout(() => {
                            Toast.info('Complete your profile to get personalized learning recommendations!');
                        }, 2000);
                    } else {
                        // Profile retrieval failed, but login was successful
                        Toast.warning('Account created successfully, but profile could not be loaded. Please refresh the page.');
                        this.hideModal();
                    }
                }
                
            } else {
                this.showFormError(form, response.message || 'Registration failed');
            }
            
        } catch (error) {
            console.error('Signup error:', error);
            let errorMessage = 'Registration failed. Please try again.';
            
            if (error.message.includes('already registered')) {
                errorMessage = 'This email is already registered. Please use a different email or try logging in.';
            } else if (error.message.includes('already taken')) {
                errorMessage = 'This username is already taken. Please choose a different username.';
            } else if (error.message.includes('Server error')) {
                errorMessage = 'Server is temporarily unavailable. Please try again later.';
            } else if (error.message.includes('Validation failed')) {
                errorMessage = 'Please check your input and try again.';
            } else {
                errorMessage = error.message || errorMessage;
            }
            
            this.showFormError(form, errorMessage);
        } finally {
            Loading.hide();
            this.setFormDisabled(form, false);
        }
    }
    
    /**
     * Validate login form
     * @param {Object} data 
     * @returns {boolean}
     */
    static validateLoginForm(data) {
        const form = document.getElementById('loginForm');
        this.clearFormErrors(form);
        
        let isValid = true;
        
        if (!data.email || !Utils.isValidEmail(data.email)) {
            this.showFieldError('loginEmail', 'Please enter a valid email address');
            isValid = false;
        }
        
        if (!data.password || data.password.length < 6) {
            this.showFieldError('loginPassword', 'Password must be at least 6 characters');
            isValid = false;
        }
        
        return isValid;
    }
    
    /**
     * Validate signup form
     * @param {Object} data 
     * @returns {boolean}
     */
    static validateSignupForm(data) {
        const form = document.getElementById('signupForm');
        this.clearFormErrors(form);
        
        let isValid = true;
        
        if (!data.username || data.username.length < 3) {
            this.showFieldError('signupUsername', 'Username must be at least 3 characters');
            isValid = false;
        }
        
        if (!data.email || !Utils.isValidEmail(data.email)) {
            this.showFieldError('signupEmail', 'Please enter a valid email address');
            isValid = false;
        }
        
        if (!data.password || data.password.length < 8) {
            this.showFieldError('signupPassword', 'Password must be at least 8 characters');
            isValid = false;
        }
        
        // Password strength check
        if (data.password && !this.isStrongPassword(data.password)) {
            this.showFieldError('signupPassword', 'Password should include letters and numbers');
            isValid = false;
        }
        
        return isValid;
    }
    
    /**
     * Check password strength
     * @param {string} password 
     * @returns {boolean}
     */
    static isStrongPassword(password) {
        // At least 8 characters, contains letter and number
        return password.length >= 8 && 
               /[a-zA-Z]/.test(password) && 
               /[0-9]/.test(password);
    }
    
    /**
     * Show form error message
     * @param {HTMLElement} form 
     * @param {string} message 
     */
    static showFormError(form, message) {
        // Remove existing error
        const existingError = form.querySelector('.form-error');
        if (existingError) {
            existingError.remove();
        }
        
        // Add new error
        const errorDiv = document.createElement('div');
        errorDiv.className = 'form-error';
        errorDiv.textContent = message;
        
        // Insert at the beginning of the form
        form.insertBefore(errorDiv, form.firstChild);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentElement) {
                errorDiv.remove();
            }
        }, 5000);
    }
    
    /**
     * Show field-specific error
     * @param {string} fieldId 
     * @param {string} message 
     */
    static showFieldError(fieldId, message) {
        const field = document.getElementById(fieldId);
        if (!field) return;
        
        // Add error class to field
        field.classList.add('error');
        
        // Find or create error message element
        const formGroup = field.closest('.form-group');
        if (formGroup) {
            // Remove existing error
            const existingError = formGroup.querySelector('.field-error');
            if (existingError) {
                existingError.remove();
            }
            
            // Add new error
            const errorSpan = document.createElement('span');
            errorSpan.className = 'field-error';
            errorSpan.textContent = message;
            errorSpan.style.color = 'var(--danger-color)';
            errorSpan.style.fontSize = 'var(--text-sm)';
            errorSpan.style.marginTop = 'var(--spacing-xs)';
            
            formGroup.appendChild(errorSpan);
            
            // Remove error when field is focused
            field.addEventListener('focus', () => {
                field.classList.remove('error');
                if (errorSpan.parentElement) {
                    errorSpan.remove();
                }
            }, { once: true });
        }
    }
    
    /**
     * Clear all form errors
     * @param {HTMLElement} form 
     */
    static clearFormErrors(form) {
        // Remove general form errors
        const formErrors = form.querySelectorAll('.form-error');
        formErrors.forEach(error => error.remove());
        
        // Remove field errors
        const fieldErrors = form.querySelectorAll('.field-error');
        fieldErrors.forEach(error => error.remove());
        
        // Remove error classes from fields
        const errorFields = form.querySelectorAll('input.error');
        errorFields.forEach(field => field.classList.remove('error'));
    }
    
    /**
     * Set form disabled state
     * @param {HTMLElement} form 
     * @param {boolean} disabled 
     */
    static setFormDisabled(form, disabled) {
        const inputs = form.querySelectorAll('input, button');
        inputs.forEach(input => {
            input.disabled = disabled;
        });
    }
    
    /**
     * Handle successful authentication
     * @param {Object} userProfile 
     */
    static handleAuthSuccess(userProfile) {
        // Dispatch auth state change event
        const event = new CustomEvent('authStateChanged', {
            detail: {
                isAuthenticated: true,
                userProfile: userProfile
            }
        });
        
        document.dispatchEvent(event);
    }
    
    /**
     * Logout user
     */
    static async logout() {
        try {
            Loading.show('Logging out...');
            
            // Call logout API
            await API.logout();
            
        } catch (error) {
            console.error('Logout error:', error);
            // Continue with logout even if API call fails
        } finally {
            // Clear authentication data
            Utils.clearAuth();
            
            // Dispatch auth state change event
            const event = new CustomEvent('authStateChanged', {
                detail: {
                    isAuthenticated: false,
                    userProfile: null
                }
            });
            
            document.dispatchEvent(event);
            
            Loading.hide();
            Toast.success('Logged out successfully');
        }
    }
    
    /**
     * Check if session is still valid
     * @returns {Promise<boolean>}
     */
    static async validateSession() {
        try {
            await API.verifyToken();
            return true;
        } catch (error) {
            // Token invalid, try refresh
            try {
                const response = await API.refreshToken();
                if (response.success) {
                    Utils.setToken(response.access_token);
                    return true;
                }
            } catch (refreshError) {
                console.error('Token refresh failed:', refreshError);
            }
            
            // Both token and refresh failed
            Utils.clearAuth();
            return false;
        }
    }
    
    /**
     * Auto-login if valid session exists
     */
    static async autoLogin() {
        const token = Utils.getToken();
        
        if (token) {
            const isValid = await this.validateSession();
            
            if (isValid) {
                try {
                    const profile = await API.getUserProfile();
                    if (profile) {
                        this.handleAuthSuccess(profile);
                        return true;
                    }
                } catch (error) {
                    console.error('Auto-login failed:', error);
                }
            }
            
            // Clear invalid session
            Utils.clearAuth();
        }
        
        return false;
    }
}

// Initialize authentication when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    Auth.init();
    
    // Attempt auto-login
    Auth.autoLogin().then(success => {
        if (success) {
            console.log('✅ Auto-login successful');
        }
    });
});

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Auth };
}
