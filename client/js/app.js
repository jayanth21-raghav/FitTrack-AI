// FitTrack AI - Frontend Application
const API_URL = 'http://127.0.0.1:8000/api';

// State Management
const state = {
    user: null,
    token: null,
    role: null,
    workouts: [],
    meals: [],
    dietPlan: null,
    adminUsers: [],
    selectedAdminUserId: null
};

// Alert Function
function showAlert(message, type = 'info') {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to body
    document.body.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function calculateBMI(weightKg, heightCm) {
    if (!weightKg || !heightCm) return null;
    const heightM = heightCm / 100;
    if (heightM <= 0) return null;
    return +(weightKg / (heightM * heightM)).toFixed(1);
}

function getBMICategory(bmi) {
    if (bmi === null) return 'BMI not available';
    if (bmi < 18.5) return 'Underweight';
    if (bmi < 25) return 'Normal weight';
    if (bmi < 30) return 'Overweight';
    return 'Obesity';
}

function updateBMISection(weight, height, age) {
    const bmiValue = calculateBMI(weight, height);
    document.getElementById('profile-bmi').textContent = bmiValue !== null ? bmiValue : '--';
    document.getElementById('profile-bmi-category').textContent = bmiValue !== null
        ? `${getBMICategory(bmiValue)}`
        : 'Enter height and weight and click Calculate BMI';
    document.getElementById('profile-weight-display').textContent = weight || '--';
    document.getElementById('profile-age-display').textContent = age || '--';
}

function handleBMICalculate() {
    const weight = parseFloat(document.getElementById('profile-weight').value);
    const height = parseFloat(document.getElementById('profile-height').value);
    const age = document.getElementById('profile-age').value;

    updateBMISection(weight, height, age);
    showAlert('BMI calculated for your current profile values', 'info');
}

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    setupEventListeners();
});

// Check if user is authenticated
function checkAuth() {
    const token = localStorage.getItem('token');
    if (token) {
        state.token = token;
        state.user = JSON.parse(localStorage.getItem('user'));
        state.role = localStorage.getItem('role') || 'user';
        updateAdminNavigation();
        showAppContainer();
        showPage('dashboard');
    } else {
        updateAdminNavigation();
        showAuthContainer();
    }
}

// Show/Hide containers
function showAuthContainer() {
    document.getElementById('auth-container').style.display = 'block';
    document.getElementById('app-container').style.display = 'none';
}

function showAppContainer() {
    document.getElementById('auth-container').style.display = 'none';
    document.getElementById('app-container').style.display = 'block';
}

// Setup Event Listeners
function setupEventListeners() {
    // Auth Forms
    document.getElementById('user-login-form').addEventListener('submit', handleUserLogin);
    document.getElementById('user-signup-form').addEventListener('submit', handleUserSignup);
    document.getElementById('admin-login-form').addEventListener('submit', handleAdminLogin);
    document.getElementById('logout-btn').addEventListener('click', handleLogout);

    // Navigation
    document.getElementById('nav-dashboard').addEventListener('click', (e) => { e.preventDefault(); showPage('dashboard'); });
    document.getElementById('nav-workouts').addEventListener('click', (e) => { e.preventDefault(); showPage('workouts'); });
    document.getElementById('nav-meals').addEventListener('click', (e) => { e.preventDefault(); showPage('meals'); });
    document.getElementById('nav-ai').addEventListener('click', (e) => { e.preventDefault(); showPage('ai-models'); });
    document.getElementById('nav-diet').addEventListener('click', (e) => { e.preventDefault(); showPage('diet-plan'); });
    document.getElementById('nav-profile').addEventListener('click', (e) => { e.preventDefault(); showPage('profile'); });
    document.getElementById('nav-admin').addEventListener('click', (e) => { e.preventDefault(); showPage('admin'); });

    // Forms
    document.getElementById('workout-form').addEventListener('submit', handleWorkoutSubmit);
    document.getElementById('meal-form').addEventListener('submit', handleMealSubmit);
    document.getElementById('profile-form').addEventListener('submit', handleProfileSubmit);
    document.getElementById('calculate-bmi-btn').addEventListener('click', handleBMICalculate);
    document.getElementById('generate-diet-plan').addEventListener('click', handleGenerateDietPlan);
    document.getElementById('admin-save-privacy').addEventListener('click', handleAdminUserSave);
    document.getElementById('admin-suspend-btn').addEventListener('click', handleAdminSuspend);
    document.getElementById('admin-reactivate-btn').addEventListener('click', handleAdminReactivate);
    document.getElementById('admin-delete-btn').addEventListener('click', handleAdminDelete);
    document.getElementById('admin-view-logs').addEventListener('click', loadAuditLogs);
}

// ============ AUTHENTICATION FUNCTIONS ============

// User Login
async function handleUserLogin(e) {
    e.preventDefault();
    const email = document.getElementById('user-login-email').value;
    const password = document.getElementById('user-login-password').value;

    try {
        const response = await axios.post(`${API_URL}/auth/login`, {
            email,
            password
        });

        const { access_token, user } = response.data;
        state.token = access_token;
        state.user = user;
        state.role = 'user';

        localStorage.setItem('token', access_token);
        localStorage.setItem('user', JSON.stringify(user));
        localStorage.setItem('role', 'user');

        document.getElementById('user-login-form').reset();
        state.role = 'user';
        updateAdminNavigation();
        showAppContainer();
        showPage('dashboard');
        showAlert('Login successful!', 'success');
    } catch (error) {
        console.error('Login error:', error);
        showAlert(error.response?.data?.detail || 'Login failed', 'danger');
    }
}

// User Signup
async function handleUserSignup(e) {
    e.preventDefault();
    const name = document.getElementById('signup-name').value;
    const email = document.getElementById('signup-email').value;
    const password = document.getElementById('signup-password').value;
    const age = parseInt(document.getElementById('signup-age').value);
    const goal = document.getElementById('signup-goal').value;

    try {
        const response = await axios.post(`${API_URL}/auth/signup`, {
            name,
            email,
            password,
            age,
            fitness_goal: goal
        });

        const { access_token, user } = response.data;
        state.token = access_token;
        state.user = user;
        state.role = 'user';

        localStorage.setItem('token', access_token);
        localStorage.setItem('user', JSON.stringify(user));
        localStorage.setItem('role', 'user');

        document.getElementById('user-signup-form').reset();
        state.role = 'user';
        updateAdminNavigation();
        showAppContainer();
        showPage('dashboard');
        showAlert('Sign up successful! Welcome!', 'success');
    } catch (error) {
        console.error('Sign up error:', error);
        showAlert(error.response?.data?.detail || 'Sign up failed', 'danger');
    }
}

// Admin Login
async function handleAdminLogin(e) {
    e.preventDefault();
    const email = document.getElementById('admin-email').value;
    const password = document.getElementById('admin-password').value;

    try {
        const response = await axios.post(`${API_URL}/auth/admin-login`, {
            email,
            password
        });

        const { access_token, user, role } = response.data;
        state.token = access_token;
        state.user = user;
        state.role = role;

        localStorage.setItem('token', access_token);
        localStorage.setItem('user', JSON.stringify(user));
        localStorage.setItem('role', role);

        document.getElementById('admin-login-form').reset();
        state.role = role;
        updateAdminNavigation();
        showAppContainer();
        showPage('dashboard');
        showAlert('Admin login successful!', 'success');
    } catch (error) {
        console.error('Admin login error:', error);
        showAlert(error.response?.data?.detail || 'Admin login failed', 'danger');
    }
}

// Logout
function handleLogout(e) {
    e.preventDefault();
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    localStorage.removeItem('role');
    state.user = null;
    state.token = null;
    state.role = null;
    state.adminUsers = [];
    state.selectedAdminUserId = null;
    updateAdminNavigation();
    document.getElementById('user-login-form').reset();
    document.getElementById('user-signup-form').reset();
    document.getElementById('admin-login-form').reset();
    showAuthContainer();
    showAlert('Logged out successfully', 'info');
}

// Page Navigation
function showPage(pageId) {
    // Hide all pages
    document.querySelectorAll('.page-section').forEach(page => {
        page.style.display = 'none';
    });

    // Show selected page
    const page = document.getElementById(pageId);
    if (page) {
        page.style.display = 'block';

        // Load page specific data
        if (pageId === 'dashboard') {
            loadDashboard();
        } else if (pageId === 'workouts') {
            loadWorkouts();
        } else if (pageId === 'meals') {
            loadMeals();
        } else if (pageId === 'ai-models') {
            // AI models page doesn't need specific loading
        } else if (pageId === 'profile') {
            loadProfile();
        } else if (pageId === 'admin') {
            loadAdminPanel();
        }
    }
}

function updateAdminNavigation() {
    const adminNavItem = document.getElementById('nav-admin-item');
    if (adminNavItem) {
        adminNavItem.classList.toggle('d-none', state.role !== 'admin');
    }
}

// ============ ADMIN FUNCTIONS ============

async function loadAdminPanel() {
    if (state.role !== 'admin') {
        return;
    }

    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const response = await axios.get(`${API_URL}/admin/users`, { headers });
        state.adminUsers = response.data;

        const usersList = document.getElementById('admin-users-list');
        if (!usersList) return;

        document.getElementById('admin-total-users').textContent = state.adminUsers.length;
        // Try to fetch metrics for more accurate counts
        try {
            const metricsRes = await axios.get(`${API_URL}/admin/metrics`, { headers });
            document.getElementById('admin-total-users').textContent = metricsRes.data.total_users || state.adminUsers.length;
            document.getElementById('admin-total-admins').textContent = metricsRes.data.total_admins || state.adminUsers.filter(user => user.role === 'admin').length;
            document.getElementById('admin-private-users').textContent = state.adminUsers.filter(user => (user.privacy_level || 'private') === 'private').length;
        } catch (e) {
            document.getElementById('admin-total-users').textContent = state.adminUsers.length;
            document.getElementById('admin-total-admins').textContent = state.adminUsers.filter(user => user.role === 'admin').length;
            document.getElementById('admin-private-users').textContent = state.adminUsers.filter(user => (user.privacy_level || 'private') === 'private').length;
        }

        if (!state.adminUsers.length) {
            usersList.innerHTML = '<p class="text-muted">No users found.</p>';
            document.getElementById('admin-user-details').innerHTML = '<p class="text-muted">Select a user to inspect their details.</p>';
            return;
        }

        usersList.innerHTML = state.adminUsers.map(user => `
            <button class="btn btn-outline-light w-100 mb-2 text-start ${user.id === state.selectedAdminUserId ? 'active' : ''}" onclick="selectAdminUser(${user.id})">
                <strong>${user.name || user.email}</strong><br>
                <small>${user.email} • ${user.privacy_level || 'private'}</small>
            </button>
        `).join('');

        if (!state.selectedAdminUserId || !state.adminUsers.some(user => user.id === state.selectedAdminUserId)) {
            selectAdminUser(state.adminUsers[0].id);
        } else {
            selectAdminUser(state.selectedAdminUserId);
        }
    } catch (error) {
        console.error('Admin panel load error:', error);
        showAlert('Unable to load admin user list', 'danger');
    }
}

async function selectAdminUser(userId) {
    const user = state.adminUsers.find(item => item.id === userId);
    if (!user) return;

    state.selectedAdminUserId = userId;
    document.getElementById('admin-user-details').innerHTML = `
        <div class="border rounded p-3">
            <h5>${user.name || user.email}</h5>
            <p class="mb-1"><strong>Email:</strong> ${user.email}</p>
            <p class="mb-1"><strong>Age:</strong> ${user.age || '--'}</p>
            <p class="mb-1"><strong>Weight:</strong> ${user.weight || '--'} kg</p>
            <p class="mb-1"><strong>Height:</strong> ${user.height || '--'} cm</p>
            <p class="mb-1"><strong>Goal:</strong> ${user.fitness_goal || '--'}</p>
            <p class="mb-1"><strong>Role:</strong> ${user.role || 'user'}</p>
            <p class="mb-1"><strong>Active:</strong> ${user.is_active === false ? 'No' : 'Yes'}</p>
            <p class="mb-0"><strong>Privacy:</strong> ${user.privacy_level || 'private'}</p>
        </div>
    `;
    document.getElementById('admin-role-select').value = user.role || 'user';
    document.getElementById('admin-privacy-select').value = user.privacy_level || 'private';

    const userButtons = document.querySelectorAll('#admin-users-list button');
    userButtons.forEach(button => {
        button.classList.toggle('active', parseInt(button.getAttribute('onclick').match(/\d+/)[0], 10) === userId);
    });
    // Enable/disable admin action buttons depending on selected user and current admin
    const suspendBtn = document.getElementById('admin-suspend-btn');
    const reactivateBtn = document.getElementById('admin-reactivate-btn');
    const deleteBtn = document.getElementById('admin-delete-btn');
    const saveBtn = document.getElementById('admin-save-privacy');
    if (suspendBtn) suspendBtn.disabled = (state.user && state.user.id === userId) || (user.is_active === false);
    if (reactivateBtn) reactivateBtn.disabled = (user.is_active === true);
    if (deleteBtn) deleteBtn.disabled = (state.user && state.user.id === userId);
    if (saveBtn) saveBtn.disabled = false;
    // Load login history for selected user
    loadSelectedUserLogins(userId);
}

async function loadSelectedUserLogins(userId) {
    const historyEl = document.getElementById('admin-login-history');
    if (!historyEl) return;
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const res = await axios.get(`${API_URL}/admin/users/${userId}/logins`, { headers });
        if (!res.data || !res.data.length) {
            historyEl.innerHTML = '<div class="text-muted">No recent logins</div>';
            return;
        }
        historyEl.innerHTML = res.data.map(e => `<div>${new Date(e.timestamp).toLocaleString()} • ${e.ip || 'IP N/A'}</div>`).join('');
    } catch (error) {
        console.error('Load user logins error:', error);
        historyEl.innerHTML = '<div class="text-danger">Failed to load logins</div>';
    }
}

document.getElementById('admin-add-workout-btn').addEventListener('click', async () => {
    if (!state.selectedAdminUserId) return showAlert('Select a user first', 'warning');
    const type = document.getElementById('admin-add-workout-type').value || 'general';
    const duration = parseInt(document.getElementById('admin-add-workout-duration').value) || 30;
    const intensity = document.getElementById('admin-add-workout-intensity').value || 'medium';
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        await axios.post(`${API_URL}/admin/users/${state.selectedAdminUserId}/workouts`, { type, duration, intensity, notes: 'Added by admin' }, { headers });
        showAlert('Workout added for user', 'success');
        loadAdminPanel();
    } catch (error) {
        console.error('Admin add workout error:', error);
        showAlert('Failed to add workout', 'danger');
    }
});

document.getElementById('admin-add-meal-btn').addEventListener('click', async () => {
    if (!state.selectedAdminUserId) return showAlert('Select a user first', 'warning');
    const name = document.getElementById('admin-add-meal-name').value || 'Meal';
    const calories = parseInt(document.getElementById('admin-add-meal-calories').value) || 300;
    const protein = parseFloat(document.getElementById('admin-add-meal-protein').value) || 0;
    const carbs = parseFloat(document.getElementById('admin-add-meal-carbs').value) || 0;
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        await axios.post(`${API_URL}/admin/users/${state.selectedAdminUserId}/meals`, { type: 'other', name, calories, protein, carbs, fat: 0 }, { headers });
        showAlert('Meal added for user', 'success');
        loadAdminPanel();
    } catch (error) {
        console.error('Admin add meal error:', error);
        showAlert('Failed to add meal', 'danger');
    }
});

async function handleAdminUserSave() {
    if (!state.selectedAdminUserId) {
        showAlert('Select a user first', 'warning');
        return;
    }

    const role = document.getElementById('admin-role-select').value;
    const privacyLevel = document.getElementById('admin-privacy-select').value;
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        await axios.put(`${API_URL}/admin/users/${state.selectedAdminUserId}`, {
            role,
            privacy_level: privacyLevel
        }, { headers });
        await axios.put(`${API_URL}/admin/users/${state.selectedAdminUserId}/privacy`, {
            privacy_level: privacyLevel
        }, { headers });

        const user = state.adminUsers.find(item => item.id === state.selectedAdminUserId);
        if (user) {
            user.role = role;
            user.privacy_level = privacyLevel;
        }
        showAlert('User settings updated', 'success');
        loadAdminPanel();
    } catch (error) {
        console.error('Admin user update error:', error);
        showAlert('Failed to update user settings', 'danger');
    }
}

async function handleAdminSuspend() {
    if (!state.selectedAdminUserId) return showAlert('Select a user first', 'warning');
    if (!confirm('Suspend this user? They will be prevented from logging in.')) return;
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const response = await axios.put(`${API_URL}/admin/users/${state.selectedAdminUserId}/suspend`, {}, { headers });
        const user = state.adminUsers.find(item => item.id === state.selectedAdminUserId);
        if (user) user.is_active = false;
        showAlert('User suspended', 'success');
        loadAdminPanel();
    } catch (error) {
        console.error('Suspend error:', error);
        showAlert('Failed to suspend user', 'danger');
    }
}

async function handleAdminReactivate() {
    if (!state.selectedAdminUserId) return showAlert('Select a user first', 'warning');
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const response = await axios.put(`${API_URL}/admin/users/${state.selectedAdminUserId}/reactivate`, {}, { headers });
        const user = state.adminUsers.find(item => item.id === state.selectedAdminUserId);
        if (user) user.is_active = true;
        showAlert('User reactivated', 'success');
        loadAdminPanel();
    } catch (error) {
        console.error('Reactivate error:', error);
        showAlert('Failed to reactivate user', 'danger');
    }
}

async function handleAdminDelete() {
    if (!state.selectedAdminUserId) return showAlert('Select a user first', 'warning');
    if (!confirm('Permanently delete this user? This cannot be undone.')) return;
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        await axios.delete(`${API_URL}/admin/users/${state.selectedAdminUserId}`, { headers });
        showAlert('User deleted', 'success');
        state.selectedAdminUserId = null;
        loadAdminPanel();
    } catch (error) {
        console.error('Delete error:', error);
        showAlert(error.response?.data?.detail || 'Failed to delete user', 'danger');
    }
}

async function loadAuditLogs() {
    const logsContainer = document.getElementById('admin-audit-logs');
    if (!logsContainer) return;
    const paginationEl = document.getElementById('admin-audit-pagination');
    let page = loadAuditLogs.currentPage || 1;
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const res = await axios.get(`${API_URL}/admin/audit?page=${page}&per_page=10`, { headers });
        const logs = res.data.logs || [];
        const total = res.data.total || 0;
        const per_page = res.data.per_page || 10;
        const current = res.data.page || page;
        loadAuditLogs.currentPage = current;
        if (!logs.length) {
            logsContainer.innerHTML = '<p class="text-muted">No audit logs available</p>';
            return;
        }
        logsContainer.innerHTML = logs.map(l => `
            <div class="p-2 border-bottom">
                <div><strong>${l.action}</strong> — <small>${new Date(l.timestamp).toLocaleString()}</small></div>
                <div class="small text-muted">By: ${l.admin_name || l.admin_email || l.admin_id} • target: ${l.target_user_id || 'N/A'}</div>
                <div class="mt-1">${l.details}</div>
            </div>
        `).join('');
        // pagination controls
        if (paginationEl) {
            const totalPages = Math.max(1, Math.ceil(total / per_page));
            paginationEl.innerHTML = `
                <div>Page ${current} / ${totalPages}</div>
                <div>
                    <button class="btn btn-sm btn-outline-primary me-2" id="audit-prev" ${current<=1? 'disabled' : ''}>Prev</button>
                    <button class="btn btn-sm btn-outline-primary" id="audit-next" ${current>=totalPages? 'disabled' : ''}>Next</button>
                </div>
            `;
            document.getElementById('audit-prev').onclick = () => { loadAuditLogs.currentPage = Math.max(1, current-1); loadAuditLogs(); };
            document.getElementById('audit-next').onclick = () => { loadAuditLogs.currentPage = Math.min(totalPages, current+1); loadAuditLogs(); };
        }
    } catch (error) {
        console.error('Load audit logs error:', error);
        showAlert('Failed to load audit logs', 'danger');
    }
}

// ============ DASHBOARD FUNCTIONS ============

async function loadDashboard() {
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        let totalCalories = 0;
        let weeklyWorkoutsCount = 0;
        let currentWeightVal = '--';

        // Load today's calories
        try {
            const mealsResponse = await axios.get(`${API_URL}/meals/today`, { headers });
            const meals = mealsResponse.data;
            totalCalories = meals.reduce((sum, meal) => sum + meal.calories, 0);
            document.getElementById('today-calories').textContent = totalCalories;
        } catch (e) {
            document.getElementById('today-calories').textContent = '0';
        }

        // Load weekly workouts
        try {
            const workoutsResponse = await axios.get(`${API_URL}/workouts/weekly`, { headers });
            const workouts = workoutsResponse.data;
            weeklyWorkoutsCount = workouts.length;
            document.getElementById('weekly-workouts').textContent = weeklyWorkoutsCount;
        } catch (e) {
            document.getElementById('weekly-workouts').textContent = '0';
        }

        // Load user profile for weight
        try {
            const profileResponse = await axios.get(`${API_URL}/user/profile`, { headers });
            const profile = profileResponse.data;
            currentWeightVal = profile.weight || '--';
            document.getElementById('current-weight').textContent = currentWeightVal;
        } catch (e) {
            document.getElementById('current-weight').textContent = '--';
        }

        // Calculate and update goal progress
        const goalProgress = calculateGoalProgress(state.user, totalCalories, weeklyWorkoutsCount);
        
        // Update Goal progress circle
        const goalProgressCircle = document.getElementById('goal-progress-circle');
        if (goalProgressCircle) {
            // Apply cyber green-cyan gradient active arc based on goal progress
            goalProgressCircle.style.background = `conic-gradient(#00f2fe 0% ${goalProgress}%, rgba(255, 255, 255, 0.1) ${goalProgress}% 100%)`;
            const progressText = goalProgressCircle.querySelector('.progress-text');
            if (progressText) {
                progressText.textContent = goalProgress + '%';
            }
        }

        // Update Calories progress bar
        const caloriesProgressBar = document.getElementById('calories-progress');
        if (caloriesProgressBar) {
            const caloriePercentage = Math.min(Math.round((totalCalories / 2000) * 100), 100);
            caloriesProgressBar.style.width = caloriePercentage + '%';
            caloriesProgressBar.textContent = caloriePercentage + '%';
        }

    } catch (error) {
        console.error('Dashboard load error:', error);
    }
}

function calculateGoalProgress(profile, caloriesLogged, workoutsCount) {
    // Simple calculation: 50% based on workout completion, 50% on calorie tracking
    const workoutScore = Math.min(workoutsCount / 4 * 100, 50); // 4 workouts per week = full score
    const calorieScore = Math.min(caloriesLogged / 2000 * 100, 50); // 2000 calories per day = full score
    return Math.round(workoutScore + calorieScore);
}

// Workout Functions
async function handleWorkoutSubmit(e) {
    e.preventDefault();
    const workoutType = document.getElementById('workout-type').value;
    const duration = document.getElementById('workout-duration').value;
    const intensity = document.getElementById('workout-intensity').value;
    const notes = document.getElementById('workout-notes').value;

    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        await axios.post(`${API_URL}/workouts`, {
            type: workoutType,
            duration: parseInt(duration),
            intensity,
            notes
        }, { headers });

        document.getElementById('workout-form').reset();
        showAlert('Workout logged successfully!', 'success');
        loadWorkouts();
    } catch (error) {
        console.error('Workout submit error:', error);
        showAlert('Failed to log workout', 'danger');
    }
}

async function loadWorkouts() {
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const response = await axios.get(`${API_URL}/workouts`, { headers });
        const workouts = response.data;

        let workoutsList = '';
        workouts.slice(0, 10).forEach(workout => {
            workoutsList += `
                <div class="list-group-item">
                    <div class="d-flex justify-content-between">
                        <div>
                            <strong>${workout.type}</strong>
                            <p class="mb-0"><small>${workout.duration} min - ${workout.intensity} | ${workout.calories_burned} cal</small></p>
                        </div>
                        <small class="text-muted">${new Date(workout.date).toLocaleDateString()}</small>
                    </div>
                </div>
            `;
        });

        document.getElementById('workouts-list').innerHTML = workoutsList || '<p>No workouts logged yet</p>';
    } catch (error) {
        console.error('Workouts load error:', error);
        document.getElementById('workouts-list').innerHTML = '<p>Error loading workouts</p>';
    }
}

// Meal Functions
async function handleMealSubmit(e) {
    e.preventDefault();
    const mealType = document.getElementById('meal-type').value;
    const mealName = document.getElementById('meal-name').value;
    const calories = document.getElementById('meal-calories').value;
    const protein = document.getElementById('meal-protein').value || 0;
    const carbs = document.getElementById('meal-carbs').value || 0;
    const fat = document.getElementById('meal-fat').value || 0;

    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        await axios.post(`${API_URL}/meals`, {
            type: mealType,
            name: mealName,
            calories: parseInt(calories),
            protein: parseFloat(protein),
            carbs: parseFloat(carbs),
            fat: parseFloat(fat)
        }, { headers });

        document.getElementById('meal-form').reset();
        showAlert('Meal logged successfully!', 'success');
        loadMeals();
    } catch (error) {
        console.error('Meal submit error:', error);
        showAlert('Failed to log meal', 'danger');
    }
}

async function loadMeals() {
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const response = await axios.get(`${API_URL}/meals/today`, { headers });
        const meals = response.data;

        let totalCalories = 0;
        let totalProtein = 0;
        let totalCarbs = 0;
        let totalFat = 0;

        let mealsList = '';
        meals.forEach(meal => {
            totalCalories += meal.calories;
            totalProtein += meal.protein || 0;
            totalCarbs += meal.carbs || 0;
            totalFat += meal.fat || 0;

            mealsList += `
                <div class="list-group-item bg-transparent border-0 mb-2 p-0">
                    <div class="glass-card d-flex justify-content-between align-items-center p-3 rounded-3 border-light-subtle">
                        <div>
                            <strong class="text-white d-block">${meal.name}</strong>
                            <span class="text-muted-custom fs-7">P: ${meal.protein}g | C: ${meal.carbs}g | F: ${meal.fat}g</span>
                        </div>
                        <span class="badge rounded-pill bg-danger-gradient py-2 px-3">${meal.calories} Cal</span>
                    </div>
                </div>
            `;
        });

        document.getElementById('meals-list').innerHTML = mealsList || '<p class="text-center text-muted-custom py-3">No meals logged today</p>';

        // Update Today's Nutrition Displays
        const targetCalories = 2000;
        const displayCal = document.getElementById('today-calories-display');
        const displayProt = document.getElementById('today-protein');
        const displayCarbs = document.getElementById('today-carbs');
        const displayFat = document.getElementById('today-fat');

        if (displayCal) displayCal.textContent = totalCalories;
        if (displayProt) displayProt.textContent = Math.round(totalProtein) + 'g';
        if (displayCarbs) displayCarbs.textContent = Math.round(totalCarbs) + 'g';
        if (displayFat) displayFat.textContent = Math.round(totalFat) + 'g';

        // Update Nutrition Progress Circle styled with active gradient
        const caloriePercentage = Math.min(Math.round((totalCalories / targetCalories) * 100), 100);
        const caloriesCircle = document.getElementById('calories-circle');
        if (caloriesCircle) {
            caloriesCircle.style.background = `conic-gradient(#ff416c 0% ${caloriePercentage}%, rgba(255, 255, 255, 0.1) ${caloriePercentage}% 100%)`;
        }

    } catch (error) {
        console.error('Meals load error:', error);
        document.getElementById('meals-list').innerHTML = '<p class="text-center text-danger">Error loading meals</p>';
    }
}

// Profile Functions
async function loadProfile() {
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const response = await axios.get(`${API_URL}/user/profile`, { headers });
        const profile = response.data;

        document.getElementById('profile-name').value = profile.name || '';
        document.getElementById('profile-email').value = profile.email || '';
        document.getElementById('profile-age').value = profile.age || '';
        document.getElementById('profile-weight').value = profile.weight || '';
        document.getElementById('profile-height').value = profile.height || '';
        document.getElementById('profile-goal').value = profile.fitness_goal || 'maintenance';
        document.getElementById('profile-display-name').textContent = profile.name || 'User';
        document.getElementById('profile-display-goal').textContent = profile.fitness_goal ? profile.fitness_goal.replace('-', ' ').toUpperCase() : 'Fitness Enthusiast';

        // Update goals in Diet Planner
        let goalCal = 2000;
        let goalProt = 150;
        const fitGoal = profile.fitness_goal || 'maintenance';
        if (fitGoal === 'weight-loss') {
            goalCal = 1600;
            goalProt = 130;
        } else if (fitGoal === 'muscle-gain') {
            goalCal = 2600;
            goalProt = 180;
        } else if (fitGoal === 'endurance') {
            goalCal = 2300;
            goalProt = 140;
        }
        
        const goalCaloriesEl = document.getElementById('goal-calories');
        const goalProteinEl = document.getElementById('goal-protein');
        if (goalCaloriesEl) goalCaloriesEl.textContent = goalCal + ' cal';
        if (goalProteinEl) goalProteinEl.textContent = goalProt + 'g';

        updateBMISection(profile.weight, profile.height, profile.age);
    } catch (error) {
        console.error('Profile load error:', error);
        showAlert('Failed to load profile', 'danger');
    }
}

async function handleProfileSubmit(e) {
    e.preventDefault();
    const name = document.getElementById('profile-name').value;
    const age = parseInt(document.getElementById('profile-age').value);
    const weight = parseFloat(document.getElementById('profile-weight').value);
    const height = parseFloat(document.getElementById('profile-height').value);
    const goal = document.getElementById('profile-goal').value;

    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        await axios.put(`${API_URL}/user/profile`, {
            name,
            age,
            weight,
            height,
            fitness_goal: goal
        }, { headers });

        updateBMISection(weight, height, age);
        document.getElementById('profile-display-name').textContent = name || 'User';
        document.getElementById('profile-display-goal').textContent = goal.replace('-', ' ').toUpperCase();
        showAlert('Profile updated successfully!', 'success');
    } catch (error) {
        console.error('Profile update error:', error);
        showAlert('Failed to update profile', 'danger');
    }
}

// Diet Plan Functions
async function handleGenerateDietPlan(e) {
    e.preventDefault();
    try {
        const headers = { 'Authorization': `Bearer ${state.token}` };
        const response = await axios.post(`${API_URL}/ai/generate-diet-plan`, {}, { headers });
        const dietPlan = response.data;

        let planHtml = '<div class="card">';
        planHtml += '<div class="card-body">';
        planHtml += '<h5 class="card-title">Your Personalized Diet Plan</h5>';
        planHtml += '<p style="white-space: pre-wrap;">' + (dietPlan.plan || 'No plan generated') + '</p>';
        planHtml += '</div></div>';

        document.getElementById('diet-plan-content').innerHTML = planHtml;
        showAlert('Diet plan generated successfully!', 'success');
    } catch (error) {
        console.error('Diet plan generation error:', error);
        showAlert('Failed to generate diet plan', 'danger');
    }
}

// ============ UTILITY FUNCTIONS ============

// Workout Plan Functions
function showWorkoutPlan(event, planType) {
    event.preventDefault();

    // Hide all plan contents
    const planContents = document.querySelectorAll('.workout-plan-content');
    planContents.forEach(content => content.classList.remove('active'));

    // Remove active class from all tabs
    const tabBtns = document.querySelectorAll('.plan-tab-btn');
    tabBtns.forEach(btn => btn.classList.remove('active'));

    // Show selected plan
    const targetPlan = document.getElementById(`${planType}-plan`);
    if (targetPlan) {
        targetPlan.classList.add('active');
    }

    // Add active class to clicked tab
    const clickedButton = event.currentTarget || event.target;
    if (clickedButton && clickedButton.classList) {
        clickedButton.classList.add('active');
    }
}

// Initialize workout plans on page load
document.addEventListener('DOMContentLoaded', () => {
    // Set default workout plan tab
    const defaultPlan = document.getElementById('beginner-plan');
    if (defaultPlan) {
        defaultPlan.classList.add('active');
    }

    // Initialize tips carousel
    initTipsCarousel();
});

// Tips Carousel Functionality
let currentTipIndex = 0;
const tips = document.querySelectorAll('.tip-slide');

function initTipsCarousel() {
    updateTipsDisplay();
}

function nextTip() {
    currentTipIndex = (currentTipIndex + 1) % tips.length;
    updateTipsDisplay();
}

function prevTip() {
    currentTipIndex = (currentTipIndex - 1 + tips.length) % tips.length;
    updateTipsDisplay();
}

function updateTipsDisplay() {
    tips.forEach((tip, index) => {
        tip.classList.toggle('active', index === currentTipIndex);
    });
    const indicator = document.querySelector('.tip-indicator');
    if (indicator) {
        indicator.textContent = `${currentTipIndex + 1} / ${tips.length}`;
    }
}

// AI Models Functions
async function generateWorkoutRecommendation() {
    await callAIModel('/ai/workout-recommendation', 'Workout Recommendation AI');
}

async function generateProgressPrediction() {
    await callAIModel('/ai/progress-prediction', 'Progress Prediction AI');
}

async function generateInjuryPrevention() {
    await callAIModel('/ai/injury-prevention', 'Injury Prevention AI');
}

async function generateMuscleBalance() {
    await callAIModel('/ai/muscle-balance', 'Muscle Balance AI');
}

async function generateRecoveryOptimization() {
    await callAIModel('/ai/recovery-optimization', 'Recovery Optimization AI');
}

async function callAIModel(endpoint, title) {
    const resultsCard = document.getElementById('ai-results-card');
    const resultsTitle = document.getElementById('ai-results-title');
    const resultsContent = document.getElementById('ai-results-content');
    const loadingDiv = document.getElementById('ai-results-loading');

    // Show results card and loading
    resultsCard.style.display = 'block';
    resultsTitle.textContent = title;
    loadingDiv.style.display = 'block';
    resultsContent.style.display = 'none';

    // Scroll to results
    resultsCard.scrollIntoView({ behavior: 'smooth' });

    try {
        const response = await axios.post(`${API_URL}${endpoint}`, {}, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        // Hide loading, show content
        loadingDiv.style.display = 'none';
        resultsContent.style.display = 'block';

        // Format and display results
        let content = response.data.recommendation || response.data.analysis || response.data.advice || response.data.recovery_plan || '';

        // Convert markdown-style formatting to HTML
        content = content
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/^## (.*$)/gm, '<h3>$1</h3>')
            .replace(/^### (.*$)/gm, '<h4>$1</h4>')
            .replace(/^- (.*$)/gm, '<li>$1</li>')
            .replace(/\n\n/g, '</p><p>')
            .replace(/\n/g, '<br>');

        // Wrap in paragraphs
        content = '<p>' + content + '</p>';

        // Fix list formatting
        content = content.replace(/<p><li>/g, '<ul><li>').replace(/<\/li><\/p>/g, '</li></ul>');

        resultsContent.innerHTML = content;

    } catch (error) {
        loadingDiv.style.display = 'none';
        resultsContent.style.display = 'block';
        resultsContent.innerHTML = `
            <div class="alert alert-danger">
                <h5><i class="fas fa-exclamation-triangle"></i> Error</h5>
                <p>Unable to generate AI analysis. Please try again later.</p>
                <small class="text-muted">${error.response?.data?.detail || error.message}</small>
            </div>
        `;
    }
}

function closeAIResults() {
    const resultsCard = document.getElementById('ai-results-card');
    if (resultsCard) {
        resultsCard.style.display = 'none';
    }
}

// Set default tab on page load
window.addEventListener('load', () => {
    if (state.token) {
        showPage('dashboard');
    }
});
