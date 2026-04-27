const API_BASE = '/api';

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
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        return await response.json();
    } catch (error) {
        console.error('API请求失败:', error);
        showToast('网络错误，请稍后重试', 'error');
        throw error;
    }
}

function checkLogin() {
    if (window.location.pathname !== '/' && 
        window.location.pathname !== '/login.html' &&
        !sessionStorage.getItem('isLoggedIn')) {
        window.location.href = '/login.html';
    }
}

function logout() {
    sessionStorage.removeItem('isLoggedIn');
    sessionStorage.removeItem('username');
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
