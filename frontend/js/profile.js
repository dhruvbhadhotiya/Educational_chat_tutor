/**
 * User profile management for Educational Chat Tutor
 */

class ProfileManager {
    constructor() {
        this.currentProfile = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadProfile();
    }

    bindEvents() {
        // Profile form submission
        const profileForm = document.getElementById('profile-form');
        if (profileForm) {
            profileForm.addEventListener('submit', (e) => this.updateProfile(e));
        }

        // Learning style selection
        const learningStyleSelect = document.getElementById('learning-style');
        if (learningStyleSelect) {
            learningStyleSelect.addEventListener('change', () => this.updateLearningStyle());
        }

        // Level selection
        const levelSelect = document.getElementById('current-level');
        if (levelSelect) {
            levelSelect.addEventListener('change', () => this.updateLevel());
        }

        // Subject preferences
        const subjectCheckboxes = document.querySelectorAll('.subject-checkbox');
        subjectCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => this.updateSubjectPreferences());
        });

        // Goals textarea
        const goalsTextarea = document.getElementById('learning-goals');
        if (goalsTextarea) {
            goalsTextarea.addEventListener('input', () => this.updateGoals());
        }

        // Schedule inputs
        const scheduleInputs = document.querySelectorAll('.schedule-input');
        scheduleInputs.forEach(input => {
            input.addEventListener('change', () => this.updateSchedule());
        });
    }

    async loadProfile() {
        try {
            const response = await API.get('/profile');
            if (response.success && response.profile) {
                this.currentProfile = response.profile;
                this.displayProfile();
                Utils.showSuccess('Profile loaded successfully!');
            } else {
                throw new Error('Invalid profile response');
            }
        } catch (error) {
            console.error('Failed to load profile:', error);
            Utils.showError('Failed to load profile. Please try again.');
        }
    }

    displayProfile() {
        if (!this.currentProfile) return;

        // Update form fields
        const learningStyleSelect = document.getElementById('learning-style');
        if (learningStyleSelect) {
            learningStyleSelect.value = this.currentProfile.learning_style || 'visual';
        }

        const levelSelect = document.getElementById('current-level');
        if (levelSelect) {
            levelSelect.value = this.currentProfile.current_level || 'beginner';
        }

        const goalsTextarea = document.getElementById('learning-goals');
        if (goalsTextarea) {
            goalsTextarea.value = this.currentProfile.learning_goals || '';
        }

        // Update subject preferences
        const preferredSubjects = this.currentProfile.preferred_subjects || [];
        const subjectCheckboxes = document.querySelectorAll('.subject-checkbox');
        subjectCheckboxes.forEach(checkbox => {
            checkbox.checked = preferredSubjects.includes(checkbox.value);
        });

        // Update schedule
        const schedule = this.currentProfile.study_schedule || {};
        Object.keys(schedule).forEach(day => {
            const input = document.getElementById(`schedule-${day}`);
            if (input) {
                input.value = schedule[day] || '';
            }
        });

        // Update statistics
        this.displayStatistics();
    }

    displayStatistics() {
        if (!this.currentProfile) return;

        const statsContainer = document.getElementById('profile-stats');
        if (!statsContainer) return;

        const stats = `
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>${this.currentProfile.total_sessions || 0}</h3>
                    <p>Total Sessions</p>
                </div>
                <div class="stat-card">
                    <h3>${this.currentProfile.total_study_time || 0}h</h3>
                    <p>Study Time</p>
                </div>
                <div class="stat-card">
                    <h3>${this.currentProfile.learning_streak || 0}</h3>
                    <p>Day Streak</p>
                </div>
                <div class="stat-card">
                    <h3>${this.currentProfile.average_quiz_score || 0}%</h3>
                    <p>Quiz Score</p>
                </div>
                <div class="stat-card">
                    <h3>${this.currentProfile.topics_mastered || 0}</h3>
                    <p>Topics Mastered</p>
                </div>
            </div>
        `;

        statsContainer.innerHTML = stats;
    }

    async updateProfile(event) {
        event.preventDefault();

        const formData = new FormData(event.target);
        const profileData = {
            learning_style: formData.get('learning_style'),
            current_level: formData.get('current_level'),
            preferred_subjects: Array.from(formData.getAll('preferred_subjects')),
            learning_goals: formData.get('learning_goals'),
            study_schedule: this.getScheduleData()
        };

        try {
            const response = await API.put('/profile', profileData);
            this.currentProfile = response.profile;
            Utils.showSuccess('Profile updated successfully!');
            this.displayProfile();
        } catch (error) {
            Utils.showError('Failed to update profile: ' + error.message);
        }
    }

    getScheduleData() {
        const schedule = {};
        const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
        
        days.forEach(day => {
            const input = document.getElementById(`schedule-${day}`);
            if (input) {
                schedule[day] = input.value || '';
            }
        });

        return schedule;
    }

    updateLearningStyle() {
        const learningStyle = document.getElementById('learning-style')?.value;
        if (learningStyle && this.currentProfile) {
            this.currentProfile.learning_style = learningStyle;
            this.saveProfile();
        }
    }

    updateLevel() {
        const level = document.getElementById('current-level')?.value;
        if (level && this.currentProfile) {
            this.currentProfile.current_level = level;
            this.saveProfile();
        }
    }

    updateSubjectPreferences() {
        const checkboxes = document.querySelectorAll('.subject-checkbox:checked');
        const subjects = Array.from(checkboxes).map(cb => cb.value);
        
        if (this.currentProfile) {
            this.currentProfile.preferred_subjects = subjects;
            this.saveProfile();
        }
    }

    updateGoals() {
        const goals = document.getElementById('learning-goals')?.value;
        if (goals !== null && this.currentProfile) {
            this.currentProfile.learning_goals = goals;
            this.saveProfile();
        }
    }

    updateSchedule() {
        if (this.currentProfile) {
            this.currentProfile.study_schedule = this.getScheduleData();
            this.saveProfile();
        }
    }

    async saveProfile() {
        try {
            await API.put('/profile', this.currentProfile);
        } catch (error) {
            console.error('Failed to save profile:', error);
        }
    }

    async exportProfile() {
        if (!this.currentProfile) return;

        const dataStr = JSON.stringify(this.currentProfile, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        
        const link = document.createElement('a');
        link.href = URL.createObjectURL(dataBlob);
        link.download = 'profile.json';
        link.click();
    }

    async importProfile(event) {
        const file = event.target.files[0];
        if (!file) return;

        try {
            const text = await file.text();
            const profileData = JSON.parse(text);
            
            const response = await API.put('/profile', profileData);
            this.currentProfile = response.profile;
            this.displayProfile();
            Utils.showSuccess('Profile imported successfully!');
        } catch (error) {
            Utils.showError('Failed to import profile: ' + error.message);
        }
    }

    resetProfile() {
        if (confirm('Are you sure you want to reset your profile? This action cannot be undone.')) {
            // Reset to default values
            this.currentProfile = {
                learning_style: 'visual',
                current_level: 'beginner',
                preferred_subjects: [],
                learning_goals: '',
                study_schedule: {}
            };
            this.displayProfile();
            this.saveProfile();
            Utils.showSuccess('Profile reset successfully!');
        }
    }
}

// Initialize profile manager when DOM is loaded
let profileManager;
document.addEventListener('DOMContentLoaded', () => {
    profileManager = new ProfileManager();
});
