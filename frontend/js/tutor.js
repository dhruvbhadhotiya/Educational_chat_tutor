/**
 * Tutor session management for Educational Chat Tutor
 */

class TutorSession {
    constructor() {
        this.currentSession = null;
        this.chatHistory = [];
        this.isTyping = false;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadChatHistory();
        
        // Check if a course is already selected
        setTimeout(() => {
            this.handleCourseSelection();
        }, 500); // Small delay to ensure app is initialized
    }

    bindEvents() {
        // New Session button
        const newSessionBtn = document.getElementById('newSessionBtn');
        if (newSessionBtn) {
            newSessionBtn.addEventListener('click', () => this.startNewSession());
        }

        // Resume button  
        const resumeSessionBtn = document.getElementById('resumeSessionBtn');
        if (resumeSessionBtn) {
            resumeSessionBtn.addEventListener('click', () => this.resumeSession());
        }

        // Send message button
        const sendBtn = document.getElementById('sendBtn');
        if (sendBtn) {
            sendBtn.addEventListener('click', () => this.sendMessage());
        }

        // Message input
        const messageInput = document.getElementById('chatInput');
        if (messageInput) {
            messageInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                }
            });
            
            // Enable/disable send button based on input
            messageInput.addEventListener('input', () => {
                const sendBtn = document.getElementById('sendBtn');
                if (sendBtn) {
                    sendBtn.disabled = !messageInput.value.trim();
                }
            });
        }

        // Subject selection
        const subjectSelect = document.getElementById('subject-select');
        if (subjectSelect) {
            subjectSelect.addEventListener('change', () => this.updateSubject());
        }

        // Generate material button
        const generateMaterialBtn = document.getElementById('generate-material-btn');
        if (generateMaterialBtn) {
            generateMaterialBtn.addEventListener('click', () => this.generateStudyMaterial());
        }

        // Generate quiz button
        const generateQuizBtn = document.getElementById('generate-quiz-btn');
        if (generateQuizBtn) {
            generateQuizBtn.addEventListener('click', () => this.generateQuiz());
        }

        // Course selector
        const courseSelect = document.getElementById('courseSelect');
        if (courseSelect) {
            courseSelect.addEventListener('change', () => this.handleCourseSelection());
        }
    }

    async startNewSession() {
        console.log('Starting new tutoring session...');
        console.log('Current course:', this.currentCourse);
        
        // Debug: Check dropdown value
        const courseSelect = document.getElementById('courseSelect');
        console.log('Dropdown value:', courseSelect ? courseSelect.value : 'dropdown not found');
        
        try {
            // Check if course is selected
            if (!this.currentCourse) {
                console.log('No course selected, trying to get from dropdown...');
                this.handleCourseSelection(); // Try to get course from dropdown
                
                if (!this.currentCourse) {
                    Utils.showWarning('Please select a course first from the dropdown above.');
                    return;
                }
            }

            const sessionData = {
                course_id: this.currentCourse.id,
                topic: 'General Discussion',
                session_type: 'tutoring',
                goals: ['Learn new concepts', 'Practice problems']
            };

            const response = await API.post('/tutor/session/start', sessionData);
            
            if (response.success && response.data && response.data.session) {
                this.currentSession = response.data.session;
                this.chatHistory = [];
                
                // Add welcome message if provided
                if (response.data.welcome_message) {
                    this.chatHistory.push({ 
                        type: 'assistant', 
                        content: response.data.welcome_message 
                    });
                }
                
                this.renderChatHistory();
                
                console.log('✅ New session started:', this.currentSession);
                
                // Save session to localStorage
                localStorage.setItem('currentSession', JSON.stringify(this.currentSession));
                
                Utils.showSuccess(`New tutoring session started for ${this.currentCourse.name}!`);
            } else {
                throw new Error('Invalid session response format');
            }
            
        } catch (error) {
            console.error('Failed to start session:', error);
            Utils.showError('Failed to start tutoring session. Please try again.');
        }
    }

    async resumeSession() {
        console.log('Resuming previous session...');
        
        try {
            // Load previous session from localStorage or API
            const savedSession = localStorage.getItem('currentSession');
            if (savedSession) {
                this.currentSession = JSON.parse(savedSession);
                this.loadChatHistory();
                Utils.showSuccess('Previous session resumed!');
            } else {
                Utils.showInfo('No previous session found. Starting a new session...');
                this.startNewSession();
            }
            
        } catch (error) {
            console.error('Failed to resume session:', error);
            Utils.showWarning('Could not resume previous session. Starting new session...');
            this.startNewSession();
        }
    }

    async sendMessage() {
        const messageInput = document.getElementById('chatInput');
        const message = messageInput?.value.trim();
        
        if (!message) return;
        
        if (!this.currentSession) {
            // Try to auto-start a session if course is selected
            if (this.currentCourse) {
                Utils.showInfo('Starting a new session for you...');
                await this.startNewSession();
                if (!this.currentSession) {
                    return; // startNewSession failed
                }
            } else {
                Utils.showError('Please select a course and start a session first.');
                return;
            }
        }

        // Add user message to chat
        this.addUserMessage(message);
        messageInput.value = '';
        
        // Disable send button
        const sendBtn = document.getElementById('sendBtn');
        if (sendBtn) sendBtn.disabled = true;

        // Show typing indicator
        this.showTypingIndicator();

        try {
            const response = await API.post('/tutor/chat', {
                session_id: this.currentSession.session_id || this.currentSession.id,
                message: message
            });

            console.log('Chat response received:', response);
            this.hideTypingIndicator();
            
            if (response.success && response.data && response.data.response) {
                console.log('AI response content:', response.data.response.content);
                this.addAssistantMessage(response.data.response.content);
                this.saveChatHistory();
            } else {
                console.error('Invalid response format:', response);
                throw new Error('Invalid chat response format');
            }

        } catch (error) {
            this.hideTypingIndicator();
            this.addAssistantMessage('Sorry, I encountered an error. Please try again.');
            Utils.showError('Failed to send message: ' + error.message);
        } finally {
            // Re-enable send button
            const sendBtn = document.getElementById('sendBtn');
            if (sendBtn) sendBtn.disabled = false;
        }
    }

    async generateStudyMaterial() {
        const topic = document.getElementById('topic-input')?.value || 'algebra';
        const subject = document.getElementById('subject-select')?.value || 'math';

        if (!this.currentSession) {
            Utils.showError('Please start a session first.');
            return;
        }

        this.showTypingIndicator();

        try {
            const response = await API.post('/tutor/generate-material', {
                session_id: this.currentSession.id,
                subject: subject,
                topic: topic
            });

            this.hideTypingIndicator();
            this.addStudyMaterial(response.material);

        } catch (error) {
            this.hideTypingIndicator();
            Utils.showError('Failed to generate material: ' + error.message);
        }
    }

    async generateQuiz() {
        const subject = document.getElementById('subject-select')?.value || 'math';
        const topic = document.getElementById('topic-input')?.value || 'algebra';

        if (!this.currentSession) {
            Utils.showError('Please start a session first.');
            return;
        }

        this.showTypingIndicator();

        try {
            const response = await API.post('/tutor/generate-quiz', {
                session_id: this.currentSession.id,
                subject: subject,
                topic: topic
            });

            this.hideTypingIndicator();
            this.showQuiz(response.quiz);

        } catch (error) {
            this.hideTypingIndicator();
            Utils.showError('Failed to generate quiz: ' + error.message);
        }
    }

    renderChatHistory() {
        const chatContainer = document.getElementById('chatMessages');
        if (!chatContainer) {
            console.error('Chat container not found');
            return;
        }

        // Clear existing messages
        chatContainer.innerHTML = '';

        // Render all messages in chat history
        this.chatHistory.forEach(msg => {
            this.addMessage(msg.type, msg.content);
        });

        // Add welcome message if no history
        if (this.chatHistory.length === 0) {
            this.addSystemMessage('Hi! I\'m your AI tutor powered by Gemini. How can I help you learn today?');
        }
    }

    addUserMessage(message) {
        this.chatHistory.push({ type: 'user', content: message });
        this.addMessage('user', message);
    }

    addAssistantMessage(message) {
        this.chatHistory.push({ type: 'assistant', content: message });
        this.addMessage('assistant', message);
    }

    addSystemMessage(message) {
        this.addMessage('system', message);
    }

    addStudyMaterial(material) {
        const chatContainer = document.getElementById('chatMessages');
        if (!chatContainer) return;

        const messageDiv = document.createElement('div');
        messageDiv.className = 'message system-message';
        messageDiv.innerHTML = `
            <div class="message-content">
                <h4>📚 Study Material Generated</h4>
                <div class="study-material">${material}</div>
            </div>
        `;
        
        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    addMessage(type, content) {
        const chatContainer = document.getElementById('chatMessages');
        if (!chatContainer) {
            console.error('Chat container not found');
            return;
        }

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        
        const icon = type === 'user' ? '👤' : type === 'assistant' ? '🤖' : 'ℹ️';
        
        messageDiv.innerHTML = `
            <div class="message-content">
                <span class="message-icon">${icon}</span>
                <div class="message-text">${content}</div>
            </div>
        `;
        
        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    showTypingIndicator() {
        this.isTyping = true;
        const chatContainer = document.getElementById('chatMessages');
        if (!chatContainer) return;

        const typingDiv = document.createElement('div');
        typingDiv.className = 'message assistant-message typing';
        typingDiv.id = 'typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-content">
                <span class="message-icon">🤖</span>
                <div class="typing-dots">
                    <span></span><span></span><span></span>
                </div>
            </div>
        `;
        
        chatContainer.appendChild(typingDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    hideTypingIndicator() {
        this.isTyping = false;
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    showChatInterface() {
        const tutorSection = document.getElementById('tutor-section');
        if (tutorSection) {
            tutorSection.style.display = 'block';
        }
    }

    showQuiz(quiz) {
        const chatContainer = document.getElementById('chatMessages');
        if (!chatContainer) return;

        const quizDiv = document.createElement('div');
        quizDiv.className = 'message system-message quiz-message';
        quizDiv.innerHTML = `
            <div class="message-content">
                <h4>📝 Quiz Generated</h4>
                <div class="quiz-content">
                    <p><strong>Question:</strong> ${quiz.question}</p>
                    <div class="quiz-options">
                        ${quiz.options.map((option, index) => 
                            `<button class="quiz-option" onclick="tutorSession.selectAnswer(${index})">${option}</button>`
                        ).join('')}
                    </div>
                </div>
            </div>
        `;
        
        chatContainer.appendChild(quizDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    async selectAnswer(answerIndex) {
        // Handle quiz answer selection
        const quizOptions = document.querySelectorAll('.quiz-option');
        quizOptions.forEach(btn => btn.disabled = true);
        
        // Show selected answer
        quizOptions[answerIndex].classList.add('selected');
        
        // TODO: Send answer to backend for evaluation
        Utils.showSuccess('Answer submitted!');
    }

    updateSubject() {
        const subject = document.getElementById('subject-select')?.value;
        if (subject && this.currentSession) {
            document.getElementById('session-info').textContent = 
                `Subject: ${subject} | Level: ${this.currentSession.level}`;
        }
    }

    loadChatHistory() {
        const savedHistory = localStorage.getItem('chat_history');
        if (savedHistory) {
            this.chatHistory = JSON.parse(savedHistory);
        }
    }

    saveChatHistory() {
        localStorage.setItem('chat_history', JSON.stringify(this.chatHistory));
    }

    /**
     * Set the current course for the tutor session
     * @param {Object} course 
     */
    setCourse(course) {
        this.currentCourse = course;
        console.log('✅ Course set for tutor session:', course.name);
        
        // Update course display if element exists
        const courseDisplay = document.getElementById('current-course-name');
        if (courseDisplay) {
            courseDisplay.textContent = course.name;
        }
        
        // Update course selector if element exists
        const courseSelector = document.getElementById('courseSelect');
        if (courseSelector) {
            courseSelector.value = course.id;
        }
    }

    /**
     * Handle course selection from dropdown
     */
    handleCourseSelection() {
        const courseSelect = document.getElementById('courseSelect');
        if (!courseSelect) {
            console.error('Course select element not found');
            return;
        }

        console.log('Course dropdown value:', courseSelect.value);
        const selectedCourseId = parseInt(courseSelect.value);
        
        if (!selectedCourseId) {
            this.currentCourse = null;
            console.log('No course selected (empty value)');
            return;
        }

        // Get the course data from the app's courses list
        if (window.app && window.app.courses) {
            console.log('Available courses:', window.app.courses.map(c => `${c.id}: ${c.name}`));
            const selectedCourse = window.app.courses.find(c => c.id === selectedCourseId);
            if (selectedCourse) {
                this.currentCourse = selectedCourse;
                console.log('✅ Course selected:', selectedCourse.name);
            } else {
                console.error('Selected course not found in courses list. Selected ID:', selectedCourseId);
            }
        } else {
            console.error('App courses not available. Window.app:', window.app);
        }
    }
}

// Initialize tutor session when DOM is loaded
let tutorSession;
document.addEventListener('DOMContentLoaded', () => {
    tutorSession = new TutorSession();
    // Make it globally accessible
    window.tutorSession = tutorSession;
});
