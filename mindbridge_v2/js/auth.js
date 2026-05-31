// Authentication JavaScript for MindBridge

// Backend API URL - Update this with your actual backend URL
const API_URL = 'http://localhost:5000/api';

// Login Form Handler
const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;

        try {
            const response = await fetch(`${API_URL}/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (response.ok) {
                // Store user session
                localStorage.setItem('userToken', data.token);
                localStorage.setItem('userName', data.user.username);
                localStorage.setItem('userEmail', data.user.email);
                localStorage.setItem('onboardingCompleted', data.user.onboarding_completed);

                // Redirect based on onboarding status
                if (data.user.onboarding_completed) {
                    window.location.href = 'dashboard.html';
                } else {
                    window.location.href = 'onboarding.html';
                }
            } else {
                alert(data.message || 'Login failed. Please check your credentials.');
            }
        } catch (error) {
            console.error('Login error:', error);
            if (error instanceof TypeError && error.message.includes('fetch')) {
                alert('Cannot connect to the server. Please ensure the backend is running.');
            } else {
                alert('An error occurred during login. Please try again later.');
            }
        }
    });
}

// Register Form Handler
const registerForm = document.getElementById('registerForm');
if (registerForm) {
    registerForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        const username = document.getElementById('username').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;

        // Validate passwords match
        if (password !== confirmPassword) {
            alert('Passwords do not match!');
            return;
        }

        // Validate password strength
        if (password.length < 8) {
            alert('Password must be at least 8 characters long!');
            return;
        }

        try {
            const response = await fetch(`${API_URL}/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username, email, password })
            });

            const data = await response.json();

            if (response.ok) {
                alert('Registration successful! Please login.');
                window.location.href = 'login.html';
            } else {
                alert(data.message || 'Registration failed. Please try again.');
            }
        } catch (error) {
            console.error('Registration error:', error);
            if (error instanceof TypeError && error.message.includes('fetch')) {
                alert('Cannot connect to the server. Please ensure the backend is running.');
            } else {
                alert('An error occurred during registration. Please try again later.');
            }
        }
    });
}

// Check if user is logged in
function checkAuth() {
    const token = localStorage.getItem('userToken');
    if (!token && window.location.pathname.includes('dashboard')) {
        window.location.href = 'login.html';
    }
}

// Initialize auth check
checkAuth();
