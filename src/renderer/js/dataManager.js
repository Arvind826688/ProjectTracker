// Data Manager - Handles all data persistence
class DataManager {
  constructor() {
    this.projects = [];
    this.settings = null;
    this.saveDebounced = Helpers.debounce(
      this.saveProjectsImmediate.bind(this), 
      CONSTANTS.SAVE_DEBOUNCE_DELAY
    );
  }

  async initialize() {
    await this.loadProjects();
    await this.loadSettings();
  }

  async loadProjects() {
    try {
      const data = await window.electronAPI.readProjects();
      this.projects = Array.isArray(data) ? data : [];
      return this.projects;
    } catch (error) {
      console.error('Failed to load projects:', error);
      this.projects = [];
      return [];
    }
  }

  saveProjects() {
    this.saveDebounced();
  }

  async saveProjectsImmediate() {
    try {
      const result = await window.electronAPI.saveProjects(this.projects);
      if (result.success) {
        console.log('Projects saved successfully');
      } else {
        console.error('Failed to save projects:', result.error);
      }
      return result;
    } catch (error) {
      console.error('Failed to save projects:', error);
      return { success: false, error: error.message };
    }
  }

  async loadSettings() {
    try {
      const settings = await window.electronAPI.readSettings();
      this.settings = settings;
      return settings;
    } catch (error) {
      console.error('Failed to load settings:', error);
      return this.getDefaultSettings();
    }
  }

  async saveSettings(settings) {
    try {
      this.settings = settings;
      const result = await window.electronAPI.saveSettings(settings);
      return result;
    } catch (error) {
      console.error('Failed to save settings:', error);
      return { success: false, error: error.message };
    }
  }

  getDefaultSettings() {
    return {
      theme: CONSTANTS.THEME.DARK,
      progressStep: CONSTANTS.DEFAULT_PROGRESS_STEP,
      overlayOpacity: 0.9,
      overlayPosition: 'top-right',
      autoStart: false,
      enableSounds: true,
      sortOrder: CONSTANTS.SORT_ORDER.MANUAL
    };
  }

  addProject(projectData) {
    const newProject = {
      id: Helpers.generateId(),
      name: projectData.name,
      description: projectData.description || '',
      progress: 0,
      deadline: projectData.deadline || null,
      category: projectData.category || '',
      createdDate: new Date().toISOString(),
      completedDate: null,
      sortOrder: this.projects.length
    };

    this.projects.push(newProject);
    this.saveProjects();
    return newProject;
  }

  updateProject(id, updates) {
    const index = this.projects.findIndex(p => p.id === id);
    if (index === -1) return null;

    const oldProgress = this.projects[index].progress;
    this.projects[index] = { ...this.projects[index], ...updates };

    if (oldProgress < 100 && updates.progress === 100) {
      this.projects[index].completedDate = new Date().toISOString();
    } else if (oldProgress === 100 && updates.progress < 100) {
      this.projects[index].completedDate = null;
    }

    this.saveProjects();
    return this.projects[index];
  }

  deleteProject(id) {
    const index = this.projects.findIndex(p => p.id === id);
    if (index === -1) return false;

    this.projects.splice(index, 1);
    this.saveProjects();
    return true;
  }

  getProject(id) {
    return this.projects.find(p => p.id === id);
  }

  getProjectsByStatus(status) {
    return this.projects.filter(p => {
      const projectStatus = Helpers.getStatusFromProgress(p.progress);
      return projectStatus === status;
    });
  }

  getActiveCount() {
    return this.getProjectsByStatus(CONSTANTS.STATUS.ACTIVE).length;
  }

  canActivateProject() {
    return this.getActiveCount() < CONSTANTS.MAX_ACTIVE_PROJECTS;
  }

  exportToCSV() {
    const headers = ['ID', 'Name', 'Progress', 'Description', 'Category', 'Deadline', 'Created', 'Completed'];
    const rows = this.projects.map(p => [
      p.id,
      p.name,
      p.progress,
      p.description,
      p.category,
      p.deadline || '',
      p.createdDate,
      p.completedDate || ''
    ]);

    const csv = [
      headers.join(','),
      ...rows.map(row => row.map(cell => `\"${cell}\"`).join(','))
    ].join('\n');

    return csv;
  }

  async backupData() {
    try {
      const result = await window.electronAPI.backupData();
      return result;
    } catch (error) {
      console.error('Backup failed:', error);
      return { success: false, error: error.message };
    }
  }
}