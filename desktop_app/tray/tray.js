// Tray menu functionality

function showOverlay() {
    console.log('Show overlay clicked');
    // This will be handled by main process
    window.close();
}

function openDashboard() {
    console.log('Open dashboard clicked');
    window.close();
}

function openSettings() {
    console.log('Open settings clicked');
    window.close();
}

function viewHistory() {
    console.log('View history clicked');
    window.close();
}

function quitApp() {
    console.log('Quit app clicked');
    // Send quit command to main process
    window.close();
}

// Update stats from main process
window.addEventListener('load', () => {
    // TODO: Fetch stats from API
    document.getElementById('transformsToday').textContent = '12';
    document.getElementById('timeSaved').textContent = '6min';
});