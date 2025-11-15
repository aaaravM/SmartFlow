// Main website JavaScript

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Navbar scroll effect
let lastScroll = 0;
const navbar = document.querySelector('.navbar');

window.addEventListener('scroll', () => {
    const currentScroll = window.pageYOffset;
    
    if (currentScroll > 100) {
        navbar.style.boxShadow = '0 2px 10px rgba(0,0,0,0.1)';
    } else {
        navbar.style.boxShadow = 'none';
    }
    
    lastScroll = currentScroll;
});

// Check authentication status
window.addEventListener('load', () => {
    const token = localStorage.getItem('authToken');
    const loginButtons = document.querySelectorAll('a[href="login.html"]');
    
    if (token) {
        // User is logged in, change "Log In" to "Dashboard"
        loginButtons.forEach(btn => {
            btn.href = 'dashboard.html';
            btn.textContent = 'Dashboard';
        });
    }
});