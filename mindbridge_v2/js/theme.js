/**
 * MindBridge V2 - Theme Management
 * Handles Light/Dark mode switching
 */

class ThemeManager {
    constructor() {
        this.currentTheme = this.getStoredTheme() || this.getSystemTheme();
        this.init();
    }

    init() {
        // Apply theme on load
        this.applyTheme(this.currentTheme);
        
        // Listen for system theme changes
        const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
        mediaQuery.addEventListener('change', (e) => {
            if (!localStorage.getItem('theme')) {
                this.applyTheme(e.matches ? 'dark' : 'light');
            }
        });
    }

    getSystemTheme() {
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }

    getStoredTheme() {
        return localStorage.getItem('theme');
    }

    applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        this.currentTheme = theme;
        this.updateToggleUI();
    }

    toggleTheme() {
        const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        this.applyTheme(newTheme);
        localStorage.setItem('theme', newTheme);
        this.saveThemeToServer(newTheme);
    }

    async saveThemeToServer(theme) {
        const token = localStorage.getItem('userToken');
        if (!token) return;

        try {
            await fetch('http://localhost:5000/api/settings', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ theme })
            });
        } catch (error) {
            console.error('Error saving theme:', error);
        }
    }

    updateToggleUI() {
        // Update all theme toggle buttons
        const toggles = document.querySelectorAll('.theme-toggle');
        toggles.forEach(toggle => {
            toggle.setAttribute('data-theme', this.currentTheme);
        });
    }
}

// Initialize theme manager
const themeManager = new ThemeManager();

// Add theme toggle function to window
window.toggleTheme = () => themeManager.toggleTheme();

// Auto-initialize theme toggles
document.addEventListener('DOMContentLoaded', () => {
    const toggles = document.querySelectorAll('.theme-toggle');
    toggles.forEach(toggle => {
        toggle.addEventListener('click', () => window.toggleTheme());
    });
});
