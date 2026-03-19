// LMS App - Plain JavaScript
const API_URL = 'http://localhost:5000';

// Storage helpers
function setToken(token) {
    localStorage.setItem('token', token);
}

function getToken() {
    return localStorage.getItem('token');
}

function setUser(user) {
    localStorage.setItem('user', JSON.stringify(user));
}

function getUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

function clearAuth() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
}

// API helpers
async function apiGet(endpoint) {
    const response = await fetch(`${API_URL}${endpoint}`, {
        headers: {
            'Authorization': `Bearer ${getToken()}`
        }
    });
    return response.json();
}

async function apiPost(endpoint, data) {
    const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${getToken()}`
        },
        body: JSON.stringify(data)
    });
    return response.json();
}

// Auth functions
async function login(email, password, userType) {
    try {
        const endpoint = userType === 'instructor' ? '/instructors/login' : '/students/login';
        const response = await fetch(`${API_URL}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ Email: email, Password: password })
        });
        
        const data = await response.json();
        
        if (data.access_token) {
            setToken(data.access_token);
            setUser({
                user_type: data.user_type,
                id: data.StudentID || data.InstructorID,
                Email: data.Email,
                FirstName: data.FirstName,
                LastName: data.LastName
            });
            return { success: true, userType: data.user_type };
        }
        
        return { success: false, message: data.detail || 'Invalid credentials' };
    } catch (error) {
        return { success: false, message: error.message };
    }
}

async function signup(userData, userType) {
    try {
        const endpoint = userType === 'instructor' ? '/instructors/register' : '/students/register';
        const response = await fetch(`${API_URL}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(userData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            return { success: true, message: data.message };
        }
        
        return { success: false, message: data.detail || 'Registration failed' };
    } catch (error) {
        return { success: false, message: error.message };
    }
}

function logout() {
    clearAuth();
    window.location.href = 'index.html';
}

function checkAuth() {
    if (!getToken()) {
        window.location.href = 'login.html';
    }
}

function updateNavigation() {
    const token = getToken();
    const loginLink = document.getElementById('login-link');
    const logoutLink = document.getElementById('logout-link');
    const dashboardLink = document.getElementById('dashboard-link');
    
    if (token) {
        if (loginLink) loginLink.classList.add('hidden');
        if (logoutLink) logoutLink.classList.remove('hidden');
        if (dashboardLink) dashboardLink.classList.remove('hidden');
    } else {
        if (loginLink) loginLink.classList.remove('hidden');
        if (logoutLink) logoutLink.classList.add('hidden');
        if (dashboardLink) dashboardLink.classList.add('hidden');
    }
}

function loadUserData() {
    const user = getUser();
    if (user) {
        const nameElement = document.getElementById('user-name');
        if (nameElement) {
            nameElement.textContent = user.FirstName;
        }
        // Update dashboard title based on user type
        const dashboardTitle = document.getElementById('dashboard-title');
        if (dashboardTitle) {
            dashboardTitle.textContent = user.user_type === 'instructor' ? 'Instructor Dashboard' : 'Student Dashboard';
        }
    }
}

// Course functions
let allCourses = [];

async function loadFeaturedCourses() {
    const container = document.getElementById('featured-courses');
    if (!container) return;
    
    try {
        const response = await fetch(`${API_URL}/courses`);
        allCourses = await response.json();
        
        // Show first 6 courses
        const featured = allCourses.slice(0, 6);
        container.innerHTML = featured.map(course => createCourseCard(course)).join('');
    } catch (error) {
        container.innerHTML = '<p style="color: var(--text-muted);">Failed to load courses</p>';
    }
}

async function loadAllCourses() {
    const container = document.getElementById('courses-list');
    if (!container) return;
    
    try {
        const response = await fetch(`${API_URL}/courses`);
        allCourses = await response.json();
        
        if (allCourses.length === 0) {
            container.innerHTML = '<p style="color: var(--text-muted);">No courses available</p>';
            return;
        }
        
        container.innerHTML = allCourses.map(course => createCourseCard(course)).join('');
    } catch (error) {
        container.innerHTML = '<p style="color: var(--text-muted);">Failed to load courses</p>';
    }
}

function createCourseCard(course) {
    const levelClass = {
        'Beginner': 'badge-beginner',
        'Intermediate': 'badge-intermediate',
        'Advanced': 'badge-advanced'
    }[course.Level] || 'badge-beginner';
    
    return `
        <div class="card">
            <div style="height: 150px; background: linear-gradient(135deg, var(--bg-accent), var(--bg-primary)); border-radius: 8px; margin-bottom: 1rem; display: flex; align-items: center; justify-content: center; font-size: 3rem;">
                📚
            </div>
            <span class="badge ${levelClass}">${course.Level}</span>
            <h3 style="margin-top: 0.5rem;">${course.Title}</h3>
            <p style="color: var(--text-muted); font-size: 0.9rem; margin: 0.5rem 0;">
                ${course.Description || 'No description available'}
            </p>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
                <span style="color: var(--text-muted); font-size: 0.9rem;">
                    ${course.InstructorName || 'Unknown Instructor'}
                </span>
                <a href="course.html?id=${course.CourseID}" class="btn btn-secondary" style="font-size: 0.85rem;">View Details</a>
            </div>
        </div>
    `;
}

function filterCourses(searchTerm) {
    const container = document.getElementById('courses-list');
    if (!container || !searchTerm) {
        loadAllCourses();
        return;
    }
    
    const filtered = allCourses.filter(course => 
        course.Title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (course.Description && course.Description.toLowerCase().includes(searchTerm.toLowerCase()))
    );
    
    container.innerHTML = filtered.length > 0 
        ? filtered.map(course => createCourseCard(course)).join('')
        : '<p style="color: var(--text-muted);">No courses found matching your search</p>';
}

// Enrollment functions
async function enrollStudent(studentId, courseId) {
    try {
        const response = await fetch(`${API_URL}/enrollments/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ StudentID: studentId, CourseID: courseId })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            return { success: true, message: data.message };
        }
        
        return { success: false, message: data.detail || 'Enrollment failed' };
    } catch (error) {
        return { success: false, message: error.message };
    }
}

async function checkEnrollment(studentId, courseId) {
    try {
        const response = await fetch(`${API_URL}/students/${studentId}/courses/${courseId}/enrollment`);
        const data = await response.json();
        return data.enrolled || false;
    } catch (error) {
        return false;
    }
}

async function loadStudentEnrollments(studentId) {
    try {
        const response = await fetch(`${API_URL}/students/${studentId}/enrollments`);
        const enrollments = await response.json();
        return enrollments;
    } catch (error) {
        return [];
    }
}

// Module and Lesson functions
async function loadCourseModules(courseId) {
    try {
        const response = await fetch(`${API_URL}/courses/${courseId}/modules`);
        const modules = await response.json();
        return modules;
    } catch (error) {
        return [];
    }
}

async function loadModuleLessons(moduleId) {
    try {
        const response = await fetch(`${API_URL}/modules/${moduleId}/lessons`);
        const lessons = await response.json();
        return lessons;
    } catch (error) {
        return [];
    }
}

// Lesson Completion functions
async function loadCourseProgress(studentId, courseId) {
    try {
        const response = await fetch(`${API_URL}/students/${studentId}/courses/${courseId}/progress`);
        const progress = await response.json();
        return progress;
    } catch (error) {
        return { modules: [], total_lessons: 0, completed_lessons: 0 };
    }
}

async function toggleLessonComplete(studentId, lessonId, isComplete) {
    try {
        const method = isComplete ? 'POST' : 'DELETE';
        const response = await fetch(`${API_URL}/students/${studentId}/lessons/${lessonId}/complete`, {
            method: method,
            headers: { 'Content-Type': 'application/json' }
        });
        const data = await response.json();
        return { success: response.ok, completed: isComplete, message: data.message };
    } catch (error) {
        return { success: false, message: error.message };
    }
}

async function checkLessonCompletion(studentId, lessonId) {
    try {
        const response = await fetch(`${API_URL}/students/${studentId}/lessons/${lessonId}/completion`);
        const data = await response.json();
        return data.completed || false;
    } catch (error) {
        return false;
    }
}

// Course Completion functions
async function completeCourse(studentId, courseId) {
    try {
        const response = await fetch(`${API_URL}/students/${studentId}/courses/${courseId}/complete`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        const data = await response.json();
        return { success: response.ok, completed: true, message: data.message };
    } catch (error) {
        return { success: false, message: error.message };
    }
}

async function generateCertificate(studentId, courseId) {
    try {
        const response = await fetch(`${API_URL}/students/${studentId}/courses/${courseId}/certificate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        const data = await response.json();
        return { success: response.ok, certificate: data, message: data.message };
    } catch (error) {
        return { success: false, message: error.message };
    }
}

async function getStudentCertificates(studentId) {
    try {
        const response = await fetch(`${API_URL}/students/${studentId}/certificates`);
        const certificates = await response.json();
        return certificates;
    } catch (error) {
        return [];
    }
}
