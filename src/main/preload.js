const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  // Project operations
  readProjects: () => ipcRenderer.invoke('read-projects'),
  saveProjects: (projects) => ipcRenderer.invoke('save-projects', projects),
  
  // Settings operations
  readSettings: () => ipcRenderer.invoke('read-settings'),
  saveSettings: (settings) => ipcRenderer.invoke('save-settings', settings),
  
  // System operations
  backupData: () => ipcRenderer.invoke('backup-data'),
  toggleOverlay: () => ipcRenderer.invoke('toggle-overlay'),
  
  // Listeners
  onNotify: (callback) => ipcRenderer.on('notify', (event, data) => callback(data)),
  onRequestOverlayData: (callback) => ipcRenderer.on('request-overlay-data', callback),
  onUpdateOverlay: (callback) => ipcRenderer.on('update-overlay', (event, data) => callback(data)),
  
  // Send overlay data
  sendOverlayData: (data) => ipcRenderer.send('overlay-data', data)
});