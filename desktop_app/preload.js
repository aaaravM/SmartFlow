const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
  // Auth
  getAuthToken: () => ipcRenderer.invoke('get-auth-token'),
  setAuthToken: (token) => ipcRenderer.invoke('set-auth-token', token),
  clearAuthToken: () => ipcRenderer.invoke('clear-auth-token'),
  
  // Transforms
  applyTransform: (data) => ipcRenderer.invoke('apply-transform', data),
  
  // UI
  hideOverlay: () => ipcRenderer.invoke('hide-overlay'),
  
  // Events
  onPrediction: (callback) => ipcRenderer.on('prediction', (event, data) => callback(data)),
  onAutoApply: (callback) => ipcRenderer.on('auto-apply', callback),
  onNavigate: (callback) => ipcRenderer.on('navigate', (event, path) => callback(path))
});