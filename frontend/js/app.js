/**
 * Main application controller for the Educational Chat Tutor
 */

class App {
    constructor() {
        this.currentSection = 'home';
        this.isAuthenticated = false;
        this.userProfile = null;
        this.courses = [];
        this.currentSession = null;
        
        this.init();
    }
    
    /**
     * Initialize the application
     */
    async init() {
        console.log('🚀 Initializing Educational Chat Tutor...');
        
        try {
            // Check authentication status
            await this.checkAuthStatus();
            
            // Initialize event listeners
            this.initEventListeners();
            
            // Initialize navigation
            this.initNavigation();
            
            // Load initial data
            await this.loadInitialData();
            
            // Initialize components
            this.initComponents();
            
            // Set initial section based on URL
            this.handleInitialRoute();
            
            console.log('✅ Application initialized successfully');
            
        } catch (error) {
            console.error('❌ Application initialization failed:', error);
            Toast.error('Failed to initialize application');
        }
    }
    
    /**
     * Check if user is authenticated and load profile
     */
    async checkAuthStatus() {
        const token = Utils.getToken();
        
        if (token) {
            try {
                // Verify token and get user profile
                const profile = await API.getUserProfile();
                if (profile) {
                    this.isAuthenticated = true;
                    this.userProfile = profile;
                    Utils.setUserProfile(profile);
                    this.updateUIForAuthenticatedUser();
                    console.log('✅ User authenticated');
                } else {
                    // Token invalid, clear auth
                    Utils.clearAuth();
                    this.isAuthenticated = false;
                }
            } catch (error) {
                console.error('Auth check failed:', error);
                Utils.clearAuth();
                this.isAuthenticated = false;
            }
        }
        
        this.updateAuthUI();
    }
    
    /**
     * Initialize event listeners
     */
    initEventListeners() {
        // Navigation links
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = link.getAttribute('href').substring(1);
                this.navigateToSection(section);
            });
        });
        
        // Auth buttons
        const loginBtn = document.getElementById('loginBtn');
        const signupBtn = document.getElementById('signupBtn');
        
        if (loginBtn) {
            loginBtn.addEventListener('click', () => Auth.showLoginModal());
        }
        
        if (signupBtn) {
            signupBtn.addEventListener('click', () => Auth.showSignupModal());
        }
        
        // Hero action buttons
        const getStartedBtn = document.getElementById('getStartedBtn');
        const demoBtn = document.getElementById('demoBtn');
        
        if (getStartedBtn) {
            getStartedBtn.addEventListener('click', () => {
                if (this.isAuthenticated) {
                    this.navigateToSection('tutor');
                } else {
                    Auth.showSignupModal();
                }
            });
        }
        
        if (demoBtn) {
            demoBtn.addEventListener('click', () => {
                this.showDemo();
            });
        }
        
        // Window events
        window.addEventListener('resize', Utils.throttle(() => {
            this.handleResize();
        }, 250));
        
        // Handle browser back/forward
        window.addEventListener('popstate', (e) => {
            this.handlePopState(e);
        });
        
        // Auth state change listener
        document.addEventListener('authStateChanged', (e) => {
            this.handleAuthStateChange(e.detail);
        });
        
        // Profile update listener
        document.addEventListener('profileUpdated', (e) => {
            this.handleProfileUpdate(e.detail);
        });
    }
    
    /**
     * Initialize navigation system
     */
    initNavigation() {
        // Set active nav link based on current section
        this.updateActiveNavLink();
    }
    
    /**
     * Load initial data
     */
    async loadInitialData() {
        try {
            // Load courses
            await this.loadCourses();
            
            // If authenticated, load user-specific data
            if (this.isAuthenticated) {
                await this.loadUserData();
            }
            
        } catch (error) {
            console.error('Failed to load initial data:', error);
        }
    }
    
    /**
     * Load courses from API
     */
    async loadCourses() {
        try {
            const response = await API.getCourses();
            if (response.success) {
                this.courses = response.courses;
                this.renderCourses();
                console.log(`📚 Loaded ${this.courses.length} courses`);
            }
        } catch (error) {
            console.error('Failed to load courses:', error);
            // Show placeholder courses
            this.showCoursesPlaceholder();
        }
    }
    
    /**
     * Load user-specific data
     */
    async loadUserData() {
        try {
            // Load enrolled courses
            // Load progress data
            // Load recent sessions
            console.log('📊 User data loaded');
        } catch (error) {
            console.error('Failed to load user data:', error);
        }
    }
    
    /**
     * Initialize components
     */
    initComponents() {
        // Initialize course selector in tutor section
        this.populateCourseSelector();
        
        // Initialize profile form if user is authenticated
        if (this.isAuthenticated && this.userProfile) {
            // Profile manager will be initialized automatically when the DOM loads
            console.log('✅ User profile available for components');
        }
    }
    
    /**
     * Handle initial route from URL
     */
    handleInitialRoute() {
        const hash = window.location.hash.substring(1);
        const validSections = ['home', 'courses', 'tutor', 'profile'];
        
        if (hash && validSections.includes(hash)) {
            this.navigateToSection(hash);
        } else {
            this.navigateToSection('home');
        }
    }
    
    /**
     * Navigate to a section
     * @param {string} section 
     */
    navigateToSection(section) {
        // Check if section requires authentication
        if ((section === 'tutor' || section === 'profile') && !this.isAuthenticated) {
            Auth.showLoginModal();
            return;
        }
        
        // Hide all sections
        document.querySelectorAll('.section').forEach(s => {
            s.classList.remove('active');
        });
        
        // Show target section
        const targetSection = document.getElementById(section);
        if (targetSection) {
            targetSection.classList.add('active');
            this.currentSection = section;
            
            // Update URL
            window.history.pushState({ section }, '', `#${section}`);
            
            // Update navigation
            this.updateActiveNavLink();
            
            // Section-specific initialization
            this.handleSectionChange(section);
        }
    }
    
    /**
     * Handle section change
     * @param {string} section 
     */
    handleSectionChange(section) {
        switch (section) {
            case 'tutor':
                if (this.isAuthenticated) {
                    // TutorSession will be initialized automatically when the DOM loads
                    console.log('✅ Navigated to tutor section');
                }
                break;
            case 'profile':
                if (this.isAuthenticated) {
                    // ProfileManager will be initialized automatically when the DOM loads
                    console.log('✅ Navigated to profile section');
                }
                break;
            case 'courses':
                this.refreshCourses();
                break;
        }
    }
    
    /**
     * Update active navigation link
     */
    updateActiveNavLink() {
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${this.currentSection}`) {
                link.classList.add('active');
            }
        });
    }
    
    /**
     * Update UI for authenticated user
     */
    updateUIForAuthenticatedUser() {
        // Update nav actions
        const navActions = document.querySelector('.nav-actions');
        if (navActions && this.userProfile) {
            navActions.innerHTML = `
                <div class="user-menu">
                    <div class="user-avatar" onclick="app.navigateToSection('profile')">
                        ${Utils.getInitials(this.userProfile.username)}
                    </div>
                    <button class="btn btn-ghost" onclick="Auth.logout()">Logout</button>
                </div>
            `;
        }
        
        // Update profile section
        if (this.userProfile) {
            const profileName = document.getElementById('profileName');
            const profileEmail = document.getElementById('profileEmail');
            const profileInitials = document.getElementById('profileInitials');
            
            if (profileName) profileName.textContent = this.userProfile.username;
            if (profileEmail) profileEmail.textContent = this.userProfile.email;
            if (profileInitials) profileInitials.textContent = Utils.getInitials(this.userProfile.username);
        }
    }
    
    /**
     * Update authentication UI
     */
    updateAuthUI() {
        if (this.isAuthenticated) {
            this.updateUIForAuthenticatedUser();
        } else {
            // Reset to guest UI
            const navActions = document.querySelector('.nav-actions');
            if (navActions) {
                navActions.innerHTML = `
                    <button class="btn btn-outline" id="loginBtn">Login</button>
                    <button class="btn btn-primary" id="signupBtn">Sign Up</button>
                `;
                
                // Re-attach event listeners
                document.getElementById('loginBtn').addEventListener('click', () => Auth.showLoginModal());
                document.getElementById('signupBtn').addEventListener('click', () => Auth.showSignupModal());
            }
        }
    }
    
    /**
     * Render courses in the courses section
     */
    renderCourses() {
        const coursesGrid = document.getElementById('coursesGrid');
        if (!coursesGrid) return;
        
        if (this.courses.length === 0) {
            coursesGrid.innerHTML = `
                <div class="empty-state">
                    <h3>No courses available</h3>
                    <p>Courses are being prepared. Please check back later.</p>
                </div>
            `;
            return;
        }
        
        coursesGrid.innerHTML = this.courses.map(course => `
            <div class="course-card" onclick="app.selectCourse(${course.id})">
                <div class="course-header">
                    <h3 class="course-title">${course.name}</h3>
                    <div class="course-meta">
                        <span class="course-badge difficulty-${course.difficulty_level}">
                            ${course.difficulty_level}
                        </span>
                        <span class="course-badge">${course.subject}</span>
                    </div>
                </div>
                
                <p class="course-description">${course.description}</p>
                
                <div class="course-topics">
                    <h4>Topics covered:</h4>
                    <div class="topics-list">
                        ${(course.topics || []).slice(0, 4).map(topic => 
                            `<span class="topic-tag">${topic}</span>`
                        ).join('')}
                        ${(course.topics || []).length > 4 ? 
                            `<span class="topic-tag">+${(course.topics || []).length - 4} more</span>` : ''
                        }
                    </div>
                </div>
                
                <div class="course-stats">
                    <div class="course-stat">
                        <span class="course-stat-number">${course.enrollment_count || 0}</span>
                        <span class="course-stat-label">Students</span>
                    </div>
                    <div class="course-stat">
                        <span class="course-stat-number">${(course.topics || []).length}</span>
                        <span class="course-stat-label">Topics</span>
                    </div>
                    <div class="course-stat">
                        <span class="course-stat-number">${course.estimated_duration || 'N/A'}</span>
                        <span class="course-stat-label">Hours</span>
                    </div>
                </div>
                
                <div class="course-actions">
                    <button class="btn btn-primary btn-block">
                        ${this.isAuthenticated ? 'Start Learning' : 'Login to Start'}
                    </button>
                </div>
            </div>
        `).join('');
    }
    
    /**
     * Show courses placeholder while loading
     */
    showCoursesPlaceholder() {
        const coursesGrid = document.getElementById('coursesGrid');
        if (!coursesGrid) return;
        
        coursesGrid.innerHTML = Array(3).fill(0).map(() => `
            <div class="course-card loading">
                <div class="skeleton skeleton-title"></div>
                <div class="skeleton skeleton-text"></div>
                <div class="skeleton skeleton-text"></div>
                <div class="skeleton skeleton-button"></div>
            </div>
        `).join('');
    }
    
    /**
     * Populate course selector in tutor section
     */
    populateCourseSelector() {
        const courseSelect = document.getElementById('courseSelect');
        if (!courseSelect) return;
        
        courseSelect.innerHTML = '<option value="">Select a course...</option>' +
            this.courses.map(course => 
                `<option value="${course.id}">${course.name} (${course.subject})</option>`
            ).join('');
    }
    
    /**
     * Handle course selection
     * @param {number} courseId 
     */
    async selectCourse(courseId) {
        if (!this.isAuthenticated) {
            Auth.showLoginModal();
            return;
        }
        
        try {
            // Convert courseId to number for comparison
            const courseIdNum = parseInt(courseId);
            const course = this.courses.find(c => c.id === courseIdNum);
            if (!course) {
                console.error('Course not found:', courseId, 'Available courses:', this.courses.map(c => c.id));
                Toast.error('Course not found');
                return;
            }
            
            // Navigate to tutor section
            this.navigateToSection('tutor');
            
            // Set course in tutor (wait for tutorSession to be initialized)
            setTimeout(() => {
                if (window.tutorSession) {
                    window.tutorSession.setCourse(course);
                } else {
                    console.warn('TutorSession not yet initialized');
                }
            }, 100);
            
            Toast.success(`Selected course: ${course.name}`);
            
        } catch (error) {
            console.error('Failed to select course:', error);
            Toast.error('Failed to select course');
        }
    }
    
    /**
     * Refresh courses data
     */
    async refreshCourses() {
        await this.loadCourses();
        this.populateCourseSelector();
    }
    
    /**
     * Show demo functionality
     */
    showDemo() {
        Toast.info('Demo functionality - showing how the AI tutor works!');
        
        // Navigate to tutor section
        this.navigateToSection('tutor');
        
        // Show demo conversation
        setTimeout(() => {
            const demoMessages = [
                { type: 'user', content: 'What is a derivative?' },
                { 
                    type: 'ai', 
                    content: 'A derivative measures how a function changes as its input changes. Think of it as the "rate of change" or the slope of a curve at any given point. For example, if you\'re driving and your speedometer shows 60 mph, that\'s the derivative of your position with respect to time!' 
                }
            ];
            
            // This would normally be handled by the Tutor component
            console.log('Demo messages:', demoMessages);
        }, 500);
    }
    
    /**
     * Handle window resize
     */
    handleResize() {
        // Responsive adjustments
        const width = window.innerWidth;
        
        if (width < 768) {
            // Mobile adjustments
            document.body.classList.add('mobile');
        } else {
            document.body.classList.remove('mobile');
        }
    }
    
    /**
     * Handle browser back/forward
     * @param {PopStateEvent} e 
     */
    handlePopState(e) {
        const section = e.state?.section || 'home';
        this.navigateToSection(section);
    }
    
    /**
     * Handle authentication state change
     * @param {Object} detail 
     */
    async handleAuthStateChange(detail) {
        this.isAuthenticated = detail.isAuthenticated;
        this.userProfile = detail.userProfile;
        
        if (this.isAuthenticated && this.userProfile) {
            Utils.setUserProfile(this.userProfile);
            await this.loadUserData();
            Toast.success(`Welcome back, ${this.userProfile.username}!`);
        } else if (this.isAuthenticated && !this.userProfile) {
            // Authentication successful but profile loading failed
            Toast.warning('Login successful, but profile could not be loaded. Please refresh the page.');
            this.isAuthenticated = false;
            Utils.clearAuth();
        } else {
            Utils.clearAuth();
            this.userProfile = null;
            // Redirect to home if on protected section
            if (this.currentSection === 'tutor' || this.currentSection === 'profile') {
                this.navigateToSection('home');
            }
        }
        
        this.updateAuthUI();
        this.populateCourseSelector();
    }
    
    /**
     * Handle profile update
     * @param {Object} detail 
     */
    handleProfileUpdate(detail) {
        this.userProfile = { ...this.userProfile, ...detail };
        Utils.setUserProfile(this.userProfile);
        this.updateUIForAuthenticatedUser();
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new App();
});

// Handle unhandled promise rejections
window.addEventListener('unhandledrejection', (e) => {
    console.error('Unhandled promise rejection:', e.reason);
    Toast.error('An unexpected error occurred');
});

// Handle JavaScript errors
window.addEventListener('error', (e) => {
    console.error('JavaScript error:', e.error);
    Toast.error('An error occurred while running the application');
});
