// Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// State Management
const state = {
    preferences: {
        experience: '',
        mood: '',
        avoid: '',
        tastePref: '',
        curiosity: ''
    }
};

// DOM Elements
const elements = {
    preferenceButtons: document.querySelectorAll('[data-preference]'),
    demoBtn: document.getElementById('demoBtn'),
    recommendBtn: document.getElementById('recommendBtn'),
    tryAgainBtn: document.getElementById('tryAgainBtn'),
    loading: document.getElementById('loading'),
    error: document.getElementById('error'),
    recommendations: document.getElementById('recommendations'),
    recommendationsList: document.getElementById('recommendationsList'),
    tastePref: document.getElementById('tastePref'),
    curiosity: document.getElementById('curiosity')
};

// Initialize
function init() {
    setupEventListeners();
}

// Event Listeners
function setupEventListeners() {
    // Preference selection
    elements.preferenceButtons.forEach(button => {
        button.addEventListener('click', handlePreferenceClick);
    });

    // Text inputs
    elements.tastePref.addEventListener('input', (e) => {
        state.preferences.tastePref = e.target.value;
    });

    elements.curiosity.addEventListener('input', (e) => {
        state.preferences.curiosity = e.target.value;
    });

    // Action buttons
    elements.demoBtn.addEventListener('click', getDemoRecommendations);
    elements.recommendBtn.addEventListener('click', getAIRecommendations);
    elements.tryAgainBtn.addEventListener('click', getAIRecommendations);
}

// Handle preference selection
function handlePreferenceClick(e) {
    const button = e.currentTarget;
    const preferenceType = button.getAttribute('data-preference');
    const value = button.getAttribute('data-value');

    // Remove selected class from siblings
    const siblings = document.querySelectorAll(`[data-preference="${preferenceType}"]`);
    siblings.forEach(sibling => sibling.classList.remove('selected'));

    // Add selected class to clicked button
    button.classList.add('selected');

    // Update state
    state.preferences[preferenceType] = value;

    console.log('Updated preferences:', state.preferences);
}

// Validate preferences
function validatePreferences() {
    const { experience, mood, avoid } = state.preferences;

    if (!experience || !mood || !avoid) {
        const missing = [];
        if (!experience) missing.push('Coffee Journey');
        if (!mood) missing.push('Vibe');
        if (!avoid) missing.push('Dietary Preferences');

        showError(`Please select: ${missing.join(', ')}`);
        return false;
    }

    return true;
}

// Get Demo Recommendations
async function getDemoRecommendations() {
    if (!validatePreferences()) return;

    showLoading(true);
    hideError();
    hideRecommendations();

    try {
        const response = await fetch(`${API_BASE_URL}/demo`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ preferences: state.preferences })
        });

        if (!response.ok) {
            throw new Error('Failed to get demo recommendations');
        }

        const result = await response.json();

        if (result.success) {
            displayRecommendations(result.data, true);
        } else {
            throw new Error(result.error || 'Unknown error');
        }
    } catch (error) {
        console.error('Demo error:', error);
        showError('Failed to get demo recommendations. Please try again.');
    } finally {
        showLoading(false);
    }
}

// Get AI Recommendations
async function getAIRecommendations() {
    if (!validatePreferences()) return;

    showLoading(true);
    hideError();
    hideRecommendations();

    try {
        const response = await fetch(`${API_BASE_URL}/recommend`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ preferences: state.preferences })
        });

        if (!response.ok) {
            throw new Error('Failed to get AI recommendations');
        }

        const result = await response.json();

        if (result.success) {
            displayRecommendations(result.data, result.demo || false);
        } else {
            throw new Error(result.error || 'Unknown error');
        }
    } catch (error) {
        console.error('API error:', error);
        showError('Failed to connect to AI service. Try Demo Mode instead or check if the server is running.');
    } finally {
        showLoading(false);
    }
}

// Display Recommendations
function displayRecommendations(data, isDemoMode = false) {
    if (!data.recommendations || data.recommendations.length === 0) {
        showError('No recommendations found. Please try again.');
        return;
    }

    const html = data.recommendations.map((coffee, index) => `
        <div class="coffee-card">
            <h3 class="coffee-name">
                <span>${index === 0 ? '☕' : '🎯'}</span>
                ${coffee.name}
            </h3>
            <p class="coffee-description">${coffee.baseDescription}</p>

            <div class="info-box">
                <strong>🌟 Why You'll Love It</strong>
                <p>${coffee.whyYoullLoveIt}</p>
            </div>

            <div class="info-box">
                <strong>✨ What Makes It Special</strong>
                <p>${coffee.uniqueFactor}</p>
            </div>

            <div class="info-box">
                <strong>🎨 Customize It Your Way</strong>
                <div class="customizations">
                    ${coffee.customizations.map(custom => `
                        <div class="custom-tag">${custom}</div>
                    `).join('')}
                </div>
            </div>
        </div>
    `).join('');

    elements.recommendationsList.innerHTML = html;

    // Update AI badge if demo mode
    const badge = document.querySelector('.ai-badge');
    if (isDemoMode) {
        badge.textContent = 'Demo Mode';
        badge.style.background = '#cba258';
    } else {
        badge.textContent = 'AI Powered';
        badge.style.background = '#cba258';
    }

    showRecommendations();

    // Smooth scroll to recommendations
    setTimeout(() => {
        elements.recommendations.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }, 100);
}

// UI Helper Functions
function showLoading(show) {
    if (show) {
        elements.loading.classList.remove('hidden');
        elements.recommendBtn.disabled = true;
        elements.demoBtn.disabled = true;
    } else {
        elements.loading.classList.add('hidden');
        elements.recommendBtn.disabled = false;
        elements.demoBtn.disabled = false;
    }
}

function showError(message) {
    elements.error.textContent = message;
    elements.error.classList.remove('hidden');

    // Scroll to error
    elements.error.scrollIntoView({
        behavior: 'smooth',
        block: 'center'
    });
}

function hideError() {
    elements.error.classList.add('hidden');
}

function showRecommendations() {
    elements.recommendations.classList.remove('hidden');
}

function hideRecommendations() {
    elements.recommendations.classList.add('hidden');
}

// Animation on scroll (optional enhancement)
function animateOnScroll() {
    const sections = document.querySelectorAll('.section');

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, {
        threshold: 0.1
    });

    sections.forEach(section => {
        section.style.opacity = '0';
        section.style.transform = 'translateY(20px)';
        section.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(section);
    });
}

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        init();
        animateOnScroll();
    });
} else {
    init();
    animateOnScroll();
}

// Log state changes (development only)
if (window.location.hostname === 'localhost') {
    window.debugState = () => console.log('Current State:', state);
}