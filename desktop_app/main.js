const { app, BrowserWindow, Tray, Menu, globalShortcut, ipcMain, screen, clipboard } = require('electron');
const path = require('path');
const Store = require('electron-store');
const axios = require('axios');

const store = new Store();
let mainWindow = null;
let overlayWindow = null;
let tray = null;
let isQuitting = false;

const API_URL = 'http://localhost:8000';

// Auto-launch on system startup
app.setLoginItemSettings({
  openAtLogin: true,
  openAsHidden: true
});

function createOverlayWindow() {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize;
  
  overlayWindow = new BrowserWindow({
    width: 400,
    height: 600,
    x: width - 420,
    y: height - 620,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: false,
    show: false,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    }
  });
  
  overlayWindow.loadFile('overlay/overlay.html');
  
  // Hide when clicking outside
  overlayWindow.on('blur', () => {
    overlayWindow.hide();
  });
  
  overlayWindow.on('closed', () => {
    overlayWindow = null;
  });
}

function createMainWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 900,
    minHeight: 600,
    show: false,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    }
  });
  
  // Load dashboard
  const token = store.get('authToken');
  if (token) {
    mainWindow.loadURL(`http://localhost:8000/dashboard.html?token=${token}`);
  } else {
    mainWindow.loadURL('http://localhost:8000/login.html');
  }
  
  mainWindow.once('ready-to-show', () => {
    if (!app.isHidden) {
      mainWindow.show();
    }
  });
  
  mainWindow.on('close', (event) => {
    if (!isQuitting) {
      event.preventDefault();
      mainWindow.hide();
      return false;
    }
  });
  
  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function createTray() {
  // Use appropriate icon based on platform
  const iconName = process.platform === 'win32' ? 'icon.ico' : 'icon.png';
  const iconPath = path.join(__dirname, 'assets', iconName);
  
  tray = new Tray(iconPath);
  
  const contextMenu = Menu.buildFromTemplate([
    {
      label: 'SmartFlow',
      enabled: false
    },
    { type: 'separator' },
    {
      label: 'Show Overlay',
      click: () => showOverlay()
    },
    {
      label: 'Open Dashboard',
      click: () => {
        if (mainWindow) {
          mainWindow.show();
          mainWindow.focus();
        } else {
          createMainWindow();
        }
      }
    },
    { type: 'separator' },
    {
      label: 'Settings',
      click: () => {
        if (mainWindow) {
          mainWindow.show();
          mainWindow.webContents.send('navigate', '/settings');
        }
      }
    },
    { type: 'separator' },
    {
      label: 'Quit SmartFlow',
      click: () => {
        isQuitting = true;
        app.quit();
      }
    }
  ]);
  
  tray.setToolTip('SmartFlow - AI Clipboard');
  tray.setContextMenu(contextMenu);
  
  // Double-click to show overlay
  tray.on('double-click', () => {
    showOverlay();
  });
}

function showOverlay() {
  if (!overlayWindow) {
    createOverlayWindow();
  }
  
  // Position near cursor
  const cursorPos = screen.getCursorScreenPoint();
  const display = screen.getDisplayNearestPoint(cursorPos);
  
  overlayWindow.setPosition(
    Math.min(cursorPos.x + 20, display.bounds.width - 420),
    Math.min(cursorPos.y + 20, display.bounds.height - 620)
  );
  
  overlayWindow.show();
  overlayWindow.focus();
  
  // Get clipboard content and analyze
  const clipboardContent = clipboard.readText();
  if (clipboardContent) {
    analyzeClipboard(clipboardContent);
  }
}

async function analyzeClipboard(content) {
  const token = store.get('authToken');
  
  if (!token || !overlayWindow) return;
  
  try {
    const response = await axios.post(
      `${API_URL}/transforms/analyze`,
      {
        content: content,
        window_title: getActiveWindowTitle()
      },
      {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      }
    );
    
    // Send prediction to overlay
    overlayWindow.webContents.send('prediction', response.data);
  } catch (error) {
    console.error('Analysis error:', error);
  }
}

function getActiveWindowTitle() {
  // Platform-specific window title detection
  // This is simplified - would need native modules for real implementation
  return 'Unknown Application';
}

function registerGlobalShortcuts() {
  // Toggle overlay: Ctrl+Shift+S
  globalShortcut.register('CommandOrControl+Shift+S', () => {
    showOverlay();
  });
  
  // Quick transform: Ctrl+Shift+T
  globalShortcut.register('CommandOrControl+Shift+T', async () => {
    const content = clipboard.readText();
    if (content) {
      await analyzeClipboard(content);
      // Auto-apply transform (simplified)
      setTimeout(() => {
        if (overlayWindow) {
          overlayWindow.webContents.send('auto-apply');
        }
      }, 500);
    }
  });
  
  // Open dashboard: Ctrl+Shift+D
  globalShortcut.register('CommandOrControl+Shift+D', () => {
    if (mainWindow) {
      mainWindow.show();
      mainWindow.focus();
    } else {
      createMainWindow();
    }
  });
}

// Clipboard monitoring
let lastClipboard = '';
function startClipboardMonitoring() {
  setInterval(() => {
    const currentClipboard = clipboard.readText();
    
    if (currentClipboard && currentClipboard !== lastClipboard) {
      lastClipboard = currentClipboard;
      
      // Notify overlay if visible
      if (overlayWindow && overlayWindow.isVisible()) {
        analyzeClipboard(currentClipboard);
      }
    }
  }, 500);
}

// IPC Handlers
ipcMain.handle('get-auth-token', () => {
  return store.get('authToken');
});

ipcMain.handle('set-auth-token', (event, token) => {
  store.set('authToken', token);
});

ipcMain.handle('clear-auth-token', () => {
  store.delete('authToken');
});

ipcMain.handle('apply-transform', async (event, transformData) => {
  const token = store.get('authToken');
  
  if (!token) return { success: false, error: 'Not authenticated' };
  
  try {
    await axios.post(
      `${API_URL}/transforms/apply`,
      transformData,
      {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      }
    );
    
    // Copy transformed content to clipboard
    clipboard.writeText(transformData.transformed_content);
    
    return { success: true };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

ipcMain.handle('hide-overlay', () => {
  if (overlayWindow) {
    overlayWindow.hide();
  }
});

// App lifecycle
app.whenReady().then(() => {
  createTray();
  createOverlayWindow();
  createMainWindow();
  registerGlobalShortcuts();
  startClipboardMonitoring();
  
  console.log('SmartFlow Desktop App Ready');
});

app.on('window-all-closed', (event) => {
  // Don't quit on window close (keep running in tray)
  event.preventDefault();
});

app.on('activate', () => {
  if (mainWindow === null) {
    createMainWindow();
  }
});

app.on('before-quit', () => {
  isQuitting = true;
  globalShortcut.unregisterAll();
});

// Handle second instance
const gotTheLock = app.requestSingleInstanceLock();

if (!gotTheLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });
}