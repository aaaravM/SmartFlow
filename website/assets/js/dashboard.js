// SmartFlow Dashboard - Clean Version
const API_URL = 'http://localhost:8000';
let ws = null;

// Connect to WebSocket
function connectWebSocket() {
    const token = localStorage.getItem('authToken');
    if (!token) return;

    ws = new WebSocket('ws://localhost:8000/ws');
    
    ws.onopen = () => {
        console.log('✓ Connected to backend');
        ws.send(JSON.stringify({ token }));
        loadDashboardData();
    };
    
    ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        handleMessage(message);
    };
    
    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
    };
}

function handleMessage(message) {
    switch (message.type) {
        case 'stats':
            updateStats(message.data);
            break;
        case 'history':
            updateHistory(message.data);
            break;
        case 'settings':
            loadSettings(message.data);
            break;
    }
}

async function loadDashboardData() {
    const token = localStorage.getItem('authToken');
    if (!token) {
        window.location.href = 'login.html';
        return;
    }

    try {
        // Load stats
        const statsRes = await fetch(`${API_URL}/transforms/stats`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const stats = await statsRes.json();
        updateStats(stats);

        // Load history
        const historyRes = await fetch(`${API_URL}/transforms/history?limit=10`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const history = await historyRes.json();
        updateHistory(history);

        // Load settings
        const settingsRes = await fetch(`${API_URL}/settings/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const settings = await settingsRes.json();
        loadSettings(settings);

    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

function updateStats(stats) {
    document.getElementById('totalTransforms').textContent = stats.total_transforms || 0;
    document.getElementById('timeSaved').textContent = (stats.time_saved_hours || 0).toFixed(1) + 'h';
}

function updateHistory(history) {
    const tbody = document.getElementById('recentTransforms');
    if (!tbody) return;

    if (history.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; color: var(--text-secondary);">No transforms yet</td></tr>';
        return;
    }

    const typeIcons = {
        'table': '📊',
        'code': '💻',
        'json': '📋',
        'url': '🔗',
        'text': '📝'
    };

    tbody.innerHTML = history.slice(0, 5).map(item => `
        <tr>
            <td>${typeIcons[item.content_type] || '📄'} ${item.content_type}</td>
            <td>${item.transform_type}</td>
            <td>${item.target_app}</td>
            <td>${formatTimeAgo(item.created_at)}</td>
            <td><span class="badge badge-success">Success</span></td>
        </tr>
    `).join('');

    // Update full history list
    const historyList = document.getElementById('historyList');
    if (historyList && history.length > 0) {
        historyList.innerHTML = history.map(item => `
            <div style="padding: 16px; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-weight: 500; margin-bottom: 4px;">
                        ${typeIcons[item.content_type] || '📄'} ${item.content_type} → ${item.transform_type}
                    </div>
                    <div style="font-size: 0.875rem; color: var(--text-secondary);">
                        ${item.target_app} • ${formatTimeAgo(item.created_at)}
                    </div>
                </div>
                <button class="btn btn-secondary" onclick="deleteTransform(${item.id})">Delete</button>
            </div>
        `).join('');
    }
}

function loadSettings(settings) {
    // Set training mode
    const modes = {
        'light': 0,
        'balanced': 1,
        'heavy': 2
    };
    const modeIndex = modes[settings.training_mode] || 0;
    const radioOptions = document.querySelectorAll('.radio-option');
    if (radioOptions[modeIndex]) {
        radioOptions.forEach(o => o.classList.remove('selected'));
        radioOptions[modeIndex].classList.add('selected');
    }

    // Set toggles
    document.querySelectorAll('.toggle').forEach((toggle, index) => {
        const settingNames = ['dark_mode', 'animations', 'save_history', 'cloud_sync'];
        if (settings[settingNames[index]]) {
            toggle.classList.add('active');
        }
    });
}

async function saveSettings() {
    const token = localStorage.getItem('authToken');
    
    // Get selected mode
    const selectedMode = document.querySelector('.radio-option.selected');
    const modes = ['light', 'balanced', 'heavy'];
    const modeIndex = Array.from(selectedMode.parentElement.children).indexOf(selectedMode);
    
    const settings = {
        training_mode: modes[modeIndex]
    };

    try {
        const response = await fetch(`${API_URL}/settings/`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(settings)
        });

        if (response.ok) {
            showNotification('Settings saved successfully!');
        }
    } catch (error) {
        console.error('Error saving settings:', error);
        showNotification('Error saving settings', 'error');
    }
}

async function deleteTransform(id) {
    if (!confirm('Delete this transform?')) return;

    const token = localStorage.getItem('authToken');

    try {
        const response = await fetch(`${API_URL}/transforms/history/${id}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            loadDashboardData();
            showNotification('Transform deleted');
        }
    } catch (error) {
        console.error('Error deleting transform:', error);
    }
}

async function clearHistory() {
    if (!confirm('Clear all history?')) return;

    const token = localStorage.getItem('authToken');

    try {
        const response = await fetch(`${API_URL}/transforms/history`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            loadDashboardData();
            showNotification('History cleared');
        }
    } catch (error) {
        console.error('Error clearing history:', error);
    }
}

function formatTimeAgo(dateString) {
    const date = new Date(dateString);
    const seconds = Math.floor((new Date() - date) / 1000);
    
    if (seconds < 60) return 'Just now';
    if (seconds < 3600) return Math.floor(seconds / 60) + ' min ago';
    if (seconds < 86400) return Math.floor(seconds / 3600) + 'h ago';
    return Math.floor(seconds / 86400) + 'd ago';
}

function showNotification(message, type = 'success') {
    // Simple notification (you can enhance this)
    alert(message);
}

async function logout() {
    const token = localStorage.getItem('authToken');
    
    try {
        await fetch(`${API_URL}/auth/logout`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });
    } catch (error) {
        console.error('Logout error:', error);
    }
    
    localStorage.clear();
    if (window.electronAPI) {
        await window.electronAPI.clearAuthToken();
    }
    window.location.href = 'login.html';
}

// Initialize on load
window.addEventListener('load', () => {
    connectWebSocket();
    
    // Add save button listeners
    document.querySelectorAll('.btn-primary').forEach(btn => {
        if (btn.textContent.includes('Save')) {
            btn.addEventListener('click', saveSettings);
        }
    });
});