// Main Application Entry Point
let dataManager;
let projectManager;
let settingsManager;
let uiManager;
let notificationManager;
let celebrationManager;

async function initializeApp() {
  try {
    dataManager = new DataManager();
    await dataManager.initialize();
    
    projectManager = new ProjectManager(dataManager);
    settingsManager = new SettingsManager(dataManager);
    notificationManager = new NotificationManager();
    celebrationManager = new CelebrationManager();
    uiManager = new UIManager(projectManager, settingsManager, notificationManager, celebrationManager);
    
    settingsManager.applySettings(dataManager.settings);
    uiManager.render();
    setupEventListeners();
    setupIPCListeners();
    
    console.log('Application initialized successfully');
  } catch (error) {
    console.error('Failed to initialize application:', error);
    notificationManager.show('Failed to start application', 'error');
  }
}

function setupEventListeners() {
  document.getElementById('addProjectBtn').addEventListener('click', () => {
    uiManager.showProjectModal();
  });
  
  document.getElementById('searchInput').addEventListener('input', (e) => {
    uiManager.handleSearch(e.target.value);
  });
  
  document.getElementById('themeToggle').addEventListener('click', () => {
    settingsManager.toggleTheme();
  });
  
  document.getElementById('settingsBtn').addEventListener('click', () => {
    uiManager.showSettingsModal();
  });
  
  document.getElementById('overlayBtn').addEventListener('click', async () => {
    await window.electronAPI.toggleOverlay();
  });
  
  document.getElementById('sortBtn').addEventListener('click', () => {
    uiManager.showSortMenu();
  });
}

function setupIPCListeners() {
  window.electronAPI.onNotify((data) => {
    notificationManager.show(data.message, data.type);
  });
  
  window.electronAPI.onRequestOverlayData(() => {
    const activeProjects = projectManager.getProjectsByStatus(CONSTANTS.STATUS.ACTIVE);
    window.electronAPI.sendOverlayData(activeProjects);
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initializeApp);
} else {
  initializeApp();
}