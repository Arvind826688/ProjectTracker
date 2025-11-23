const { app, BrowserWindow, Tray, Menu, ipcMain, globalShortcut, screen } = require('electron');
const path = require('path');
const fs = require('fs');

let mainWindow = null;
let overlayWindow = null;
let tray = null;

const DATA_DIR = path.join(app.getPath('userData'), 'data');
const PROJECTS_FILE = path.join(DATA_DIR, 'projects.json');
const SETTINGS_FILE = path.join(DATA_DIR, 'settings.json');
const BACKUP_DIR = path.join(app.getPath('userData'), 'backups');

// Ensure data directories exist
function ensureDirectories() {
  if (!fs.existsSync(DATA_DIR)) {
    fs.mkdirSync(DATA_DIR, { recursive: true });
  }
  if (!fs.existsSync(BACKUP_DIR)) {
    fs.mkdirSync(BACKUP_DIR, { recursive: true });
  }
}

// Create main window
function createMainWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 700,
    backgroundColor: '#121212',
    frame: true,
    show: false,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    }
  });

  mainWindow.loadFile(path.join(__dirname, 'index.html'));

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
  });

  mainWindow.on('close', (event) => {
    if (!app.isQuitting) {
      event.preventDefault();
      mainWindow.hide();
      
      if (mainWindow.webContents) {
        mainWindow.webContents.send('notify', {
          message: 'Disciplin is running in the system tray',
          type: 'info'
        });
      }
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  if (process.argv.includes('--dev')) {
    mainWindow.webContents.openDevTools();
  }
}

// Create overlay window
function createOverlayWindow() {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize;
  
  overlayWindow = new BrowserWindow({
    width: 300,
    height: 250,
    x: width - 320,
    y: 20,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: false,
    focusable: false,
    show: false,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    }
  });

  overlayWindow.loadFile(path.join(__dirname, 'overlay.html'));
  overlayWindow.setIgnoreMouseEvents(true, { forward: true });

  overlayWindow.on('closed', () => {
    overlayWindow = null;
  });
}

// Create system tray
function createTray() {
  const trayIconPath = path.join(__dirname, 'assets', 'icons', 'tray-icon.png');
  tray = new Tray(trayIconPath);

  const contextMenu = Menu.buildFromTemplate([
    {
      label: 'Open Disciplin',
      click: () => {
        if (mainWindow) {
          mainWindow.show();
          mainWindow.focus();
        }
      }
    },
    {
      label: 'Toggle Overlay',
      click: () => {
        toggleOverlay();
      }
    },
    { type: 'separator' },
    {
      label: 'Start on Boot',
      type: 'checkbox',
      checked: app.getLoginItemSettings().openAtLogin,
      click: (menuItem) => {
        app.setLoginItemSettings({
          openAtLogin: menuItem.checked,
          openAsHidden: false
        });
      }
    },
    { type: 'separator' },
    {
      label: 'Backup Data',
      click: () => {
        backupData();
      }
    },
    {
      label: 'Restore Data',
      click: () => {
        if (mainWindow) {
          mainWindow.webContents.send('open-restore-dialog');
        }
      }
    },
    { type: 'separator' },
    {
      label: 'Quit',
      click: () => {
        app.isQuitting = true;
        app.quit();
      }
    }
  ]);

  tray.setContextMenu(contextMenu);
  tray.setToolTip('Disciplin - Progress Tracker');

  tray.on('click', () => {
    if (mainWindow) {
      if (mainWindow.isVisible()) {
        mainWindow.hide();
      } else {
        mainWindow.show();
        mainWindow.focus();
      }
    }
  });
}

// Toggle overlay window
function toggleOverlay() {
  if (!overlayWindow) {
    createOverlayWindow();
  }

  if (overlayWindow.isVisible()) {
    overlayWindow.hide();
  } else {
    overlayWindow.show();
    if (mainWindow) {
      mainWindow.webContents.send('request-overlay-data');
    }
  }
}

// Backup data
function backupData() {
  const timestamp = new Date().toISOString().replace(/:/g, '-').split('.')[0];
  const backupFile = path.join(BACKUP_DIR, `backup-${timestamp}.json`);

  try {
    const projectsData = fs.existsSync(PROJECTS_FILE) 
      ? fs.readFileSync(PROJECTS_FILE, 'utf8') 
      : '[]';
    const settingsData = fs.existsSync(SETTINGS_FILE) 
      ? fs.readFileSync(SETTINGS_FILE, 'utf8') 
      : '{}';

    const backup = {
      timestamp: new Date().toISOString(),
      projects: JSON.parse(projectsData),
      settings: JSON.parse(settingsData)
    };

    fs.writeFileSync(backupFile, JSON.stringify(backup, null, 2));

    if (mainWindow) {
      mainWindow.webContents.send('notify', {
        message: `Backup created successfully: ${path.basename(backupFile)}`,
        type: 'success'
      });
    }
  } catch (error) {
    console.error('Backup failed:', error);
    if (mainWindow) {
      mainWindow.webContents.send('notify', {
        message: 'Backup failed: ' + error.message,
        type: 'error'
      });
    }
  }
}

// IPC Handlers
ipcMain.handle('read-projects', async () => {
  try {
    if (fs.existsSync(PROJECTS_FILE)) {
      const data = fs.readFileSync(PROJECTS_FILE, 'utf8');
      return JSON.parse(data);
    }
    return [];
  } catch (error) {
    console.error('Error reading projects:', error);
    return [];
  }
});

ipcMain.handle('save-projects', async (event, projects) => {
  try {
    fs.writeFileSync(PROJECTS_FILE, JSON.stringify(projects, null, 2));
    
    if (overlayWindow && overlayWindow.isVisible()) {
      const activeProjects = projects.filter(p => p.progress > 0 && p.progress < 100);
      overlayWindow.webContents.send('update-overlay', activeProjects);
    }
    
    return { success: true };
  } catch (error) {
    console.error('Error saving projects:', error);
    return { success: false, error: error.message };
  }
});

ipcMain.handle('read-settings', async () => {
  try {
    if (fs.existsSync(SETTINGS_FILE)) {
      const data = fs.readFileSync(SETTINGS_FILE, 'utf8');
      return JSON.parse(data);
    }
    return getDefaultSettings();
  } catch (error) {
    console.error('Error reading settings:', error);
    return getDefaultSettings();
  }
});

ipcMain.handle('save-settings', async (event, settings) => {
  try {
    fs.writeFileSync(SETTINGS_FILE, JSON.stringify(settings, null, 2));
    return { success: true };
  } catch (error) {
    console.error('Error saving settings:', error);
    return { success: false, error: error.message };
  }
});

ipcMain.handle('backup-data', async () => {
  backupData();
  return { success: true };
});

ipcMain.handle('toggle-overlay', async () => {
  toggleOverlay();
  return { success: true };
});

ipcMain.on('overlay-data', (event, activeProjects) => {
  if (overlayWindow && overlayWindow.isVisible()) {
    overlayWindow.webContents.send('update-overlay', activeProjects);
  }
});

function getDefaultSettings() {
  return {
    theme: 'dark',
    progressStep: 5,
    overlayOpacity: 0.9,
    overlayPosition: 'top-right',
    autoStart: false,
    enableSounds: true,
    sortOrder: 'manual'
  };
}

// App lifecycle
app.whenReady().then(() => {
  ensureDirectories();
  createMainWindow();
  createTray();

  globalShortcut.register('CommandOrControl+Shift+D', () => {
    if (mainWindow) {
      if (mainWindow.isVisible()) {
        mainWindow.hide();
      } else {
        mainWindow.show();
        mainWindow.focus();
      }
    }
  });

  globalShortcut.register('CommandOrControl+Shift+O', () => {
    toggleOverlay();
  });

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createMainWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  app.isQuitting = true;
});

app.on('will-quit', () => {
  globalShortcut.unregisterAll();
});