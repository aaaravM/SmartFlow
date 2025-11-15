const API_URL = 'http://localhost:8000';

async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const btn = event.target.querySelector('button[type="submit"]');
    
    btn.textContent = 'Logging in...';
    btn.disabled = true;
    
    try {
        const formData = new FormData();
        formData.append('username', email);
        formData.append('password', password);
        
        const response = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Login failed');
        }
        
        // Store token
        localStorage.setItem('authToken', data.access_token);
        localStorage.setItem('refreshToken', data.refresh_token);
        
        // Store in Electron if available
        if (window.electronAPI) {
            await window.electronAPI.setAuthToken(data.access_token);
        }
        
        // Redirect to dashboard
        window.location.href = 'dashboard.html';
        
    } catch (error) {
        alert('Error: ' + error.message);
        btn.textContent = 'Log In';
        btn.disabled = false;
    }
}

async function handleSignup(event) {
    event.preventDefault();
    
    const fullname = document.getElementById('fullname').value;
    const username = document.getElementById('username').value;
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const btn = event.target.querySelector('button[type="submit"]');
    
    btn.textContent = 'Creating account...';
    btn.disabled = true;
    
    try {
        const response = await fetch(`${API_URL}/auth/signup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                email: email,
                username: username,
                password: password,
                full_name: fullname
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Signup failed');
        }
        
        // Auto-login after signup
        const loginFormData = new FormData();
        loginFormData.append('username', email);
        loginFormData.append('password', password);
        
        const loginResponse = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            body: loginFormData
        });
        
        const loginData = await loginResponse.json();
        
        if (loginResponse.ok) {
            localStorage.setItem('authToken', loginData.access_token);
            localStorage.setItem('refreshToken', loginData.refresh_token);
            
            if (window.electronAPI) {
                await window.electronAPI.setAuthToken(loginData.access_token);
            }
            
            window.location.href = 'dashboard.html';
        } else {
            window.location.href = 'login.html';
        }
        
    } catch (error) {
        alert('Error: ' + error.message);
        btn.textContent = 'Create Account';
        btn.disabled = false;
    }
}

async function logout() {
    const token = localStorage.getItem('authToken');
    
    if (token) {
        try {
            await fetch(`${API_URL}/auth/logout`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });
        } catch (error) {
            console.error('Logout error:', error);
        }
    }
    
    localStorage.removeItem('authToken');
    localStorage.removeItem('refreshToken');
    
    if (window.electronAPI) {
        await window.electronAPI.clearAuthToken();
    }
    
    window.location.href = 'login.html';
}

// Check auth on page load
window.addEventListener('load', () => {
    const currentPage = window.location.pathname;
    const token = localStorage.getItem('authToken');
    
    if (currentPage.includes('dashboard.html') && !token) {
        window.location.href = 'login.html';
    }
});