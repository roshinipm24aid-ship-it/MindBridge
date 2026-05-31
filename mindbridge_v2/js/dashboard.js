// Dashboard JavaScript for MindBridge

const API_URL = 'http://localhost:5000/api';

// Check authentication
const userToken = localStorage.getItem('userToken');
const userName = localStorage.getItem('userName');

if (!userToken) {
    window.location.href = 'login.html';
}

// Check onboarding status
const onboardingCompleted = localStorage.getItem('onboardingCompleted');
if (onboardingCompleted === 'false') {
    window.location.href = 'onboarding.html';
}

// Display user name and profile info
document.getElementById('userName').textContent = userName || 'Anonymous User';

const userEmail = localStorage.getItem('userEmail');
const profileNameInput = document.getElementById('profileName');
if (profileNameInput) profileNameInput.value = userName || 'Anonymous User';

const profileEmailInput = document.getElementById('profileEmail');
if (profileEmailInput) profileEmailInput.value = userEmail || 'user@example.com';

// Navigation between pages
const navItems = document.querySelectorAll('.nav-item');
const contentPages = document.querySelectorAll('.content-page');

navItems.forEach(item => {
    item.addEventListener('click', function (e) {
        e.preventDefault();

        // Remove active class from all nav items and pages
        navItems.forEach(nav => nav.classList.remove('active'));
        contentPages.forEach(page => page.classList.remove('active'));

        // Add active class to clicked nav item
        this.classList.add('active');

        // Show corresponding page
        const pageName = this.dataset.page;
        const page = document.getElementById(`${pageName}Page`);
        if (page) {
            page.classList.add('active');
            updatePageTitle(pageName);
        }
    });
});

// Update page title and subtitle
function updatePageTitle(pageName) {
    const titles = {
        'chat': { title: 'AI Chat Support', subtitle: 'Connect with your empathetic AI companion' },
        'diary': { title: 'My Diary', subtitle: 'Express your thoughts and feelings' },
        'mood': { title: 'Mood Tracker', subtitle: 'Monitor your emotional patterns' },
        'stress-relief': { title: 'Stress Relief', subtitle: 'Tools to help you find calm' },
        'profile': { title: 'Your Profile', subtitle: 'Manage your account settings' }
    };

    const pageInfo = titles[pageName];
    if (pageInfo) {
        document.getElementById('pageTitle').textContent = pageInfo.title;
        document.getElementById('pageSubtitle').textContent = pageInfo.subtitle;
    }
}

// Logout functionality
document.querySelector('.logout-btn').addEventListener('click', function () {
    if (confirm('Are you sure you want to logout?')) {
        localStorage.removeItem('userToken');
        localStorage.removeItem('userName');
        window.location.href = 'login.html';
    }
});

// Diary functionality
const diaryForm = document.getElementById('diaryForm');
const emojiButtons = document.querySelectorAll('.emoji-btn');
let selectedMood = '';

emojiButtons.forEach(btn => {
    btn.addEventListener('click', function () {
        emojiButtons.forEach(b => b.classList.remove('selected'));
        this.classList.add('selected');
        selectedMood = this.dataset.mood;
    });
});

diaryForm.addEventListener('submit', async function (e) {
    e.preventDefault();

    const entry = document.getElementById('diaryEntry').value;

    if (!selectedMood) {
        alert('Please select a mood emoji!');
        return;
    }

    if (!entry.trim()) {
        alert('Please write something in your diary!');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/diary`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${userToken}`
            },
            body: JSON.stringify({
                mood: selectedMood,
                entry: entry,
                timestamp: new Date().toISOString()
            })
        });

        if (response.ok) {
            alert('Diary entry saved successfully!');
            document.getElementById('diaryEntry').value = '';
            emojiButtons.forEach(b => b.classList.remove('selected'));
            selectedMood = '';
            loadDiaryEntries();
        }
    } catch (error) {
        console.error('Error saving diary:', error);
        // Save locally if offline
        saveDiaryLocally(selectedMood, entry);
    }
});

// Save diary entry locally
function saveDiaryLocally(mood, entry) {
    const entries = JSON.parse(localStorage.getItem('diaryEntries') || '[]');
    entries.unshift({
        mood: mood,
        entry: entry,
        date: new Date().toISOString()
    });
    localStorage.setItem('diaryEntries', JSON.stringify(entries));
    alert('Saved offline! Entry will sync when online.');
    loadDiaryEntries();
}

// Load diary entries
async function loadDiaryEntries() {
    const entriesList = document.querySelector('.entries-list');

    // Try to load from server first
    try {
        const response = await fetch(`${API_URL}/diary`, {
            headers: {
                'Authorization': `Bearer ${userToken}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            displayEntries(data.entries);
            return;
        }
    } catch (error) {
        console.log('Loading from local storage...');
    }

    // Fallback to local storage
    const localEntries = JSON.parse(localStorage.getItem('diaryEntries') || '[]');
    displayEntries(localEntries);
}

function displayEntries(entries) {
    const entriesList = document.querySelector('.entries-list');

    if (entries.length === 0) {
        entriesList.innerHTML = '<p style="color: var(--text-light); text-align: center;">No diary entries yet. Start writing!</p>';
        return;
    }

    const moodEmojis = {
        'happy': '😊',
        'sad': '😢',
        'anxious': '😰',
        'angry': '😠',
        'calm': '😌',
        'tired': '😴'
    };

    entriesList.innerHTML = entries.slice(0, 5).map(entry => `
        <div class="entry-card">
            <div class="entry-header">
                <span class="entry-date">${new Date(entry.date || entry.timestamp).toLocaleDateString()}</span>
                <span class="entry-mood">${moodEmojis[entry.mood] || '😊'}</span>
            </div>
            <div class="entry-content">${entry.entry}</div>
        </div>
    `).join('');
}

// Profile form
const profileForm = document.getElementById('profileForm');
if (profileForm) {
    profileForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        const name = document.getElementById('profileName').value;
        const email = document.getElementById('profileEmail').value;

        try {
            const response = await fetch(`${API_URL}/profile`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${userToken}`
                },
                body: JSON.stringify({ name, email })
            });

            if (response.ok) {
                localStorage.setItem('userName', name);
                document.getElementById('userName').textContent = name;
                alert('Profile updated successfully!');
            }
        } catch (error) {
            console.error('Error updating profile:', error);
            alert('Error updating profile. Please try again.');
        }
    });
}

// Stress Relief Tools

// Helper to stop all activities
function stopAllStressRelief() {
    // Stop Breathing
    const breathingModal = document.getElementById('breathingModal');
    if (breathingModal) breathingModal.classList.remove('active');
    if (breathingInterval) clearInterval(breathingInterval);
    if (breathingTimeouts && breathingTimeouts.length > 0) {
        breathingTimeouts.forEach(timeout => clearTimeout(timeout));
        breathingTimeouts = [];
    }
    const breathingCircle = document.getElementById('breathingCircle');
    const breathingText = document.getElementById('breathingText');
    if (breathingCircle) breathingCircle.className = 'breathing-circle';
    if (breathingText) breathingText.textContent = 'Inhale';

    // Stop Meditation
    const meditationModal = document.getElementById('meditationModal');
    if (meditationModal) meditationModal.classList.remove('active');
    if (meditationInterval) clearInterval(meditationInterval);
    const meditationVisual = document.getElementById('meditationVisual');
    const meditationTimer = document.getElementById('meditationTimer');
    const meditationInstruction = document.getElementById('meditationInstruction');
    if (meditationVisual) {
        meditationVisual.classList.remove('active-pulse');
    }
    if (meditationTimer) meditationTimer.textContent = '60';
    if (meditationInstruction) meditationInstruction.textContent = 'Focus on the pulsing light.';

    // Stop Distraction
    const distractionModal = document.getElementById('distractionModal');
    if (distractionModal) distractionModal.classList.remove('active');
    // Clear bubbles securely
    const bubbleCanvas = document.getElementById('bubbleCanvas');
    if (bubbleCanvas) {
        bubbleCanvas.innerHTML = '';
    }
}

// 1. Box Breathing (4-4-4-4)
let breathingInterval;
let breathingTimeouts = [];

function startBreathing() {
    stopAllStressRelief(); // Auto-stop others

    const modal = document.getElementById('breathingModal');
    modal.classList.add('active');

    const text = document.getElementById('breathingText');
    const circle = document.getElementById('breathingCircle');

    // Reset state
    text.textContent = 'Get Ready...';
    circle.className = 'breathing-circle'; // Reset animations

    // Start sequence after short delay
    const startTimeout = setTimeout(() => {
        // Check if still active before starting
        if (!modal.classList.contains('active')) return;

        runBreathingCycle(text, circle);
        breathingInterval = setInterval(() => runBreathingCycle(text, circle), 16000); // 16s total cycle
    }, 1000);
    breathingTimeouts.push(startTimeout);
}

function runBreathingCycle(text, circle) {
    if (!document.getElementById('breathingModal').classList.contains('active')) return;

    // Inhale (4s)
    text.textContent = 'Inhale...';
    circle.className = 'breathing-circle inhale';

    const holdInhaleTimeout = setTimeout(() => {
        if (!document.getElementById('breathingModal').classList.contains('active')) return;
        // Hold (4s)
        text.textContent = 'Hold...';
        circle.className = 'breathing-circle hold-inhale';

        const exhaleTimeout = setTimeout(() => {
            if (!document.getElementById('breathingModal').classList.contains('active')) return;
            // Exhale (4s)
            text.textContent = 'Exhale...';
            circle.className = 'breathing-circle exhale';

            const holdExhaleTimeout = setTimeout(() => {
                if (!document.getElementById('breathingModal').classList.contains('active')) return;
                // Hold (4s)
                text.textContent = 'Hold...';
                circle.className = 'breathing-circle hold-exhale';
            }, 4000);
            breathingTimeouts.push(holdExhaleTimeout);
        }, 4000);
        breathingTimeouts.push(exhaleTimeout);
    }, 4000);
    breathingTimeouts.push(holdInhaleTimeout);
}

function closeBreathing() {
    stopAllStressRelief();
}

// 2. Quick Meditation (1 Minute)
let meditationInterval;

function startMeditation() {
    stopAllStressRelief(); // Auto-stop others

    const modal = document.getElementById('meditationModal');
    modal.classList.add('active');

    let timeLeft = 60;
    const timerDisplay = document.getElementById('meditationTimer');
    const visual = document.getElementById('meditationVisual');
    const instruction = document.getElementById('meditationInstruction');

    // Reset Visuals
    visual.classList.add('active-pulse');

    timerDisplay.textContent = timeLeft;
    instruction.textContent = "Breathe naturally and focus on the light.";

    meditationInterval = setInterval(() => {
        timeLeft--;
        timerDisplay.textContent = timeLeft;

        if (timeLeft <= 0) {
            clearInterval(meditationInterval);
            instruction.textContent = "Session Complete. Well done.";
            visual.classList.remove('active-pulse'); // Stop pulsing when done
        }
    }, 1000);
}

function closeMeditation() {
    stopAllStressRelief();
}

// 3. Bubble Pop Distraction
function startDistraction() {
    stopAllStressRelief(); // Auto-stop others

    const modal = document.getElementById('distractionModal');
    modal.classList.add('active');
    createBubbles();
}

function createBubbles() {
    const container = document.getElementById('bubbleCanvas');
    if (!container) return;

    container.innerHTML = ''; // Clear existing

    const colors = ['#E07A5F', '#4A7C59', '#F4D35E', '#6B9BD1'];

    for (let i = 0; i < 20; i++) {
        const bubble = document.createElement('div');
        bubble.className = 'bubble';

        // Random positioning and styling
        const size = Math.random() * 60 + 40; // 40-100px
        bubble.style.width = `${size}px`;
        bubble.style.height = `${size}px`;
        bubble.style.left = `${Math.random() * 80 + 10}%`;
        bubble.style.top = `${Math.random() * 80 + 10}%`;
        bubble.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];

        // Float animation delay
        bubble.style.animationDelay = `${Math.random() * 2}s`;

        // Pop interaction
        bubble.addEventListener('click', function (e) {
            popBubble(e.target);
        });

        container.appendChild(bubble);
    }
}

function popBubble(element) {
    element.style.transform = 'scale(1.5)';
    element.style.opacity = '0';

    // Play sound if desired (optional)

    setTimeout(() => {
        element.remove();
        // Check if all popped
        const container = document.getElementById('bubbleCanvas');
        if (container && container.children.length === 0) {
            container.innerHTML = '<div class="completion-message"><h3>All Popped!</h3><button class="btn btn-primary" onclick="createBubbles()">Play Again</button></div>';
        }
    }, 200);
}

function closeDistraction() {
    stopAllStressRelief();
}

// Load mood data
async function loadMoodData() {
    try {
        const response = await fetch(`${API_URL}/mood`, {
            headers: {
                'Authorization': `Bearer ${userToken}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            updateMoodStats(data.statistics);
            renderMoodChart(data.statistics.mood_counts);
        }
    } catch (error) {
        console.error('Error loading mood data:', error);
    }
}

function updateMoodStats(stats) {
    // Update Total Entries
    const totalEntriesElement = document.getElementById('totalEntries');
    if (totalEntriesElement) {
        totalEntriesElement.textContent = stats.total_entries;
    }

    // Update Dominant Mood
    const dominantMoodElement = document.getElementById('dominantMoodEmoji');
    const dominantMoodText = document.getElementById('dominantMoodText');

    const moodEmojis = {
        'happy': '😊',
        'sad': '😢',
        'anxious': '😰',
        'angry': '😠',
        'calm': '😌',
        'tired': '😴',
        'neutral': '😐'
    };

    if (dominantMoodElement && dominantMoodText) {
        dominantMoodElement.textContent = moodEmojis[stats.dominant_mood] || '😐';
        dominantMoodText.textContent = stats.dominant_mood.charAt(0).toUpperCase() + stats.dominant_mood.slice(1);
    }

    // Update Streak (Placeholder logic for now, or fetch diary entries to calculate)
    // For now, let's just show "Active" if they have entries
    const streakElement = document.getElementById('currentStreak');
    if (streakElement) {
        streakElement.textContent = stats.total_entries > 0 ? "Active" : "0";
    }
}

let moodChart = null;

function renderMoodChart(moodCounts) {
    const ctx = document.getElementById('moodChart');
    if (!ctx) return;

    // Prepare data
    const labels = Object.keys(moodCounts);
    const data = Object.values(moodCounts);

    // Define colors matching our theme
    const colors = {
        'happy': '#F4D35E',   // Gold
        'sad': '#6B9BD1',     // Blue
        'anxious': '#E07A5F', // Terra Cotta
        'angry': '#E57373',   // Red
        'calm': '#4A7C59',    // Sage
        'tired': '#AAB7B8',   // Grey
        'neutral': '#E6E2D8'  // Beige
    };

    const backgroundColors = labels.map(label => colors[label] || '#CCCCCC');

    // Destroy existing chart if it exists
    if (moodChart) {
        moodChart.destroy();
    }

    moodChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
            datasets: [{
                data: data,
                backgroundColor: backgroundColors,
                borderWidth: 0,
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: {
                            family: "'Outfit', sans-serif",
                            size: 14
                        },
                        usePointStyle: true,
                        padding: 20
                    }
                }
            },
            cutout: '70%',
            animation: {
                animateScale: true,
                animateRotate: true
            }
        }
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function () {
    loadDiaryEntries();
    loadMoodData();
});
