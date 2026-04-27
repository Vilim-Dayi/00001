const API_BASE = '/api';
const TOKEN_KEY = 'auth_token';
const USERNAME_KEY = 'auth_username';

function getToken() {
    return sessionStorage.getItem(TOKEN_KEY);
}

function setToken(token) {
    sessionStorage.setItem(TOKEN_KEY, token);
}

function clearToken() {
    sessionStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(USERNAME_KEY);
}

function isLoggedIn() {
    return getToken() !== null;
}

function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => toast.classList.add('show'), 10);
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

async function apiRequest(url, options = {}) {
    try {
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        const token = getToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        const response = await fetch(url, {
            ...options,
            headers: headers
        });
        
        if (response.status === 401) {
            clearToken();
            showToast('登录已过期，请重新登录', 'error');
            setTimeout(() => {
                window.location.href = '/login.html';
            }, 1000);
            return { success: false, message: '登录已过期' };
        }
        
        if (response.status === 403) {
            showToast('权限不足', 'error');
            return { success: false, message: '权限不足' };
        }
        
        if (response.status === 404) {
            showToast('请求的资源不存在', 'error');
            return { success: false, message: '请求的资源不存在' };
        }
        
        if (!response.ok) {
            try {
                const errorData = await response.json();
                showToast(errorData.message || '请求失败', 'error');
                return errorData || { success: false, message: '请求失败' };
            } catch (e) {
                showToast('请求失败: ' + response.statusText, 'error');
                return { success: false, message: '请求失败: ' + response.statusText };
            }
        }
        
        return await response.json();
    } catch (error) {
        console.error('API请求失败:', error);
        showToast('网络错误，请稍后重试', 'error');
        throw error;
    }
}

function checkLogin() {
    const path = window.location.pathname;
    if (path !== '/' && 
        path !== '/login.html' &&
        !isLoggedIn()) {
        window.location.href = '/login.html';
    }
}

function logout() {
    clearToken();
    window.location.href = '/login.html';
}

function validateForm(formData) {
    const errors = [];
    
    if (formData.studentId && !formData.studentId.trim()) {
        errors.push('学号不能为空');
    }
    
    if (formData.name && !formData.name.trim()) {
        errors.push('姓名不能为空');
    }
    
    if (formData.className && !formData.className.trim()) {
        errors.push('班级不能为空');
    }
    
    if (formData.phone) {
        if (!formData.phone.trim()) {
            errors.push('手机号不能为空');
        } else if (!/^1[3-9]\d{9}$/.test(formData.phone.trim())) {
            errors.push('手机号格式不正确（应为11位数字）');
        }
    }
    
    return errors;
}

function validateStudentId(studentId) {
    if (!studentId || !studentId.trim()) {
        return { valid: false, message: '学号不能为空' };
    }
    const trimmed = studentId.trim();
    if (trimmed.length > 20) {
        return { valid: false, message: '学号长度不能超过20个字符' };
    }
    if (!/^[a-zA-Z0-9]+$/.test(trimmed)) {
        return { valid: false, message: '学号只能包含字母和数字' };
    }
    return { valid: true, value: trimmed };
}

function validateName(name) {
    if (!name || !name.trim()) {
        return { valid: false, message: '姓名不能为空' };
    }
    const trimmed = name.trim();
    if (trimmed.length > 50) {
        return { valid: false, message: '姓名长度不能超过50个字符' };
    }
    return { valid: true, value: trimmed };
}

function validateClassName(className) {
    if (!className || !className.trim()) {
        return { valid: false, message: '班级不能为空' };
    }
    const trimmed = className.trim();
    if (trimmed.length > 50) {
        return { valid: false, message: '班级长度不能超过50个字符' };
    }
    return { valid: true, value: trimmed };
}

function validatePhone(phone) {
    if (!phone || !phone.trim()) {
        return { valid: false, message: '手机号不能为空' };
    }
    const trimmed = phone.trim();
    if (!/^1[3-9]\d{9}$/.test(trimmed)) {
        return { valid: false, message: '手机号格式不正确（应为11位数字，以1开头）' };
    }
    return { valid: true, value: trimmed };
}

function validateScore(score) {
    if (score === null || score === undefined || score === '') {
        return { valid: true, value: null };
    }
    
    const num = parseFloat(score);
    if (isNaN(num)) {
        return { valid: false, message: '请输入有效的数字' };
    }
    if (num < 0 || num > 100) {
        return { valid: false, message: '成绩必须在0-100之间' };
    }
    return { valid: true, value: num };
}

function formatScore(score) {
    if (score === null || score === undefined) {
        return '-';
    }
    return score.toFixed(1);
}

function getScoreBadge(score) {
    if (score === null || score === undefined) {
        return '';
    }
    if (score < 60) {
        return '<span class="badge badge-danger">不及格</span>';
    }
    if (score >= 90) {
        return '<span class="badge badge-success">优秀</span>';
    }
    return '<span class="badge badge-warning">及格</span>';
}

function setActiveNav(page) {
    const navLinks = document.querySelectorAll('.sidebar ul li a');
    navLinks.forEach(link => {
        if (link.getAttribute('data-page') === page) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}
