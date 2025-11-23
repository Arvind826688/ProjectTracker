// UI Manager - Handles all UI rendering and interactions
class UIManager {
  constructor(projectManager, settingsManager, notificationManager, celebrationManager) {
    this.projectManager = projectManager;
    this.settingsManager = settingsManager;
    this.notificationManager = notificationManager;
    this.celebrationManager = celebrationManager;
    this.currentProjectToDelete = null;
    this.initializeModals();
  }

  initializeModals() {
    this.setupProjectModal();
    this.setupDeleteModal();
    this.setupSettingsModal();
  }

  setupProjectModal() {
    const modal = document.getElementById('projectModal');
    const closeBtn = document.getElementById('modalClose');
    const cancelBtn = document.getElementById('modalCancel');
    const saveBtn = document.getElementById('modalSave');

    closeBtn.addEventListener('click', () => this.hideProjectModal());
    cancelBtn.addEventListener('click', () => this.hideProjectModal());
    saveBtn.addEventListener('click', () => this.saveProject());

    modal.addEventListener('click', (e) => {
      if (e.target === modal) this.hideProjectModal();
    });
  }

  setupDeleteModal() {
    const modal = document.getElementById('deleteModal');
    const closeBtn = document.getElementById('deleteModalClose');
    const cancelBtn = document.getElementById('deleteCancel');
    const confirmBtn = document.getElementById('deleteConfirm');

    closeBtn.addEventListener('click', () => this.hideDeleteModal());
    cancelBtn.addEventListener('click', () => this.hideDeleteModal());
    confirmBtn.addEventListener('click', () => this.confirmDelete());

    modal.addEventListener('click', (e) => {
      if (e.target === modal) this.hideDeleteModal();
    });
  }

  setupSettingsModal() {
    const modal = document.getElementById('settingsModal');
    const closeBtn = document.getElementById('settingsModalClose');
    const saveBtn = document.getElementById('settingsSave');
    const backupBtn = document.getElementById('backupBtn');
    const exportBtn = document.getElementById('exportBtn');

    closeBtn.addEventListener('click', () => this.hideSettingsModal());
    saveBtn.addEventListener('click', () => this.saveSettings());
    backupBtn.addEventListener('click', () => this.handleBackup());
    exportBtn.addEventListener('click', () => this.handleExport());

    const opacitySlider = document.getElementById('overlayOpacity');
    const opacityValue = document.getElementById('opacityValue');
    opacitySlider.addEventListener('input', (e) => {
      opacityValue.textContent = `${Math.round(e.target.value * 100)}%`;
    });

    modal.addEventListener('click', (e) => {
      if (e.target === modal) this.hideSettingsModal();
    });
  }

  render() {
    this.renderProjects();
    this.updateCounts();
  }

  renderProjects(filteredProjects = null) {
    const projects = filteredProjects || this.projectManager.getAllProjects();
    
    const upcoming = projects.filter(p => Helpers.getStatusFromProgress(p.progress) === CONSTANTS.STATUS.UPCOMING);
    const active = projects.filter(p => Helpers.getStatusFromProgress(p.progress) === CONSTANTS.STATUS.ACTIVE);
    const completed = projects.filter(p => Helpers.getStatusFromProgress(p.progress) === CONSTANTS.STATUS.COMPLETED);

    this.renderProjectSection('upcomingGrid', upcoming);
    this.renderProjectSection('activeGrid', active);
    this.renderProjectSection('completedGrid', completed);

    this.updateCounts();
  }

  renderProjectSection(gridId, projects) {
    const grid = document.getElementById(gridId);
    grid.innerHTML = '';

    projects.forEach(project => {
      const card = this.createProjectCard(project);
      grid.appendChild(card);
    });
  }

  createProjectCard(project) {
    const card = document.createElement('div');
    card.className = 'project-card';
    card.dataset.id = project.id;
    
    if (project.deadline && Helpers.isOverdue(project.deadline) && project.progress < 100) {
      card.classList.add('overdue');
    }

    const progressStep = this.projectManager.dataManager.settings?.progressStep || CONSTANTS.DEFAULT_PROGRESS_STEP;

    card.innerHTML = `
      <div class="project-header">
        <div class="project-info">
          <h3 class="project-name">${Helpers.escapeHtml(project.name)}</h3>
          ${project.category ? `<span class="project-category">${Helpers.escapeHtml(project.category)}</span>` : ''}
        </div>
        <div class="project-actions">
          <button class="action-btn delete" data-id="${project.id}" title="Delete project">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
              <path d="M3 4h10M5 4V3a1 1 0 011-1h4a1 1 0 011 1v1M6 7v5M10 7v5M4 4l1 10h6l1-10"/>
            </svg>
          </button>
        </div>
      </div>
      
      <div class="project-progress">
        <div class="progress-header">
          <span class="progress-value">${project.progress}%</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" style="width: ${project.progress}%"></div>
        </div>
        <div class="progress-controls">
          <button class="progress-btn decrement" data-id="${project.id}" ${project.progress === 0 ? 'disabled' : ''}>
            − ${progressStep}%
          </button>
          <button class="progress-btn increment" data-id="${project.id}" ${project.progress === 100 ? 'disabled' : ''}>
            + ${progressStep}%
          </button>
        </div>
      </div>
      
      ${project.description || project.deadline ? `
        <div class="project-details">
          ${project.description ? `<p class="project-description">${Helpers.escapeHtml(project.description)}</p>` : ''}
          <div class="project-meta">
            ${project.deadline ? `
              <div class="meta-item">
                <svg width="14" height="14" viewBox="0 0 14 14" fill="currentColor">
                  <circle cx="7" cy="7" r="6" stroke="currentColor" fill="none"/>
                  <path d="M7 3v4l3 2"/>
                </svg>
                <span>${Helpers.formatDate(project.deadline)}</span>
              </div>
            ` : ''}
            ${project.createdDate ? `
              <div class="meta-item">
                <span>Created ${Helpers.formatDate(project.createdDate)}</span>
              </div>
            ` : ''}
          </div>
        </div>
      ` : ''}
    `;

    card.querySelector('.delete').addEventListener('click', (e) => {
      e.stopPropagation();
      this.showDeleteModal(project);
    });

    const incrementBtn = card.querySelector('.increment');
    const decrementBtn = card.querySelector('.decrement');

    if (incrementBtn) {
      incrementBtn.addEventListener('click', () => this.handleProgressChange(project.id, progressStep));
    }

    if (decrementBtn) {
      decrementBtn.addEventListener('click', () => this.handleProgressChange(project.id, -progressStep));
    }

    return card;
  }

  handleProgressChange(projectId, delta) {
    try {
      const result = this.projectManager.updateProgress(projectId, delta);
      
      if (result.completed) {
        this.celebrationManager.celebrate();
        this.notificationManager.show('🎉 Project completed!', 'success');
      }
      
      this.render();
      this.sendOverlayUpdate();
    } catch (error) {
      if (error.message === 'ACTIVE_LIMIT_REACHED') {
        this.notificationManager.show('Maximum of 5 active projects reached!', 'warning');
      } else {
        this.notificationManager.show('Failed to update progress', 'error');
      }
    }
  }

  updateCounts() {
    const stats = this.projectManager.getStatistics();
    
    document.getElementById('activeCount').textContent = stats.active;
    document.getElementById('activeCountDisplay').textContent = stats.active;
    document.getElementById('upcomingCount').textContent = stats.upcoming;
    document.getElementById('completedCount').textContent = stats.completed;
  }

  showProjectModal(project = null) {
    const modal = document.getElementById('projectModal');
    const title = document.getElementById('modalTitle');
    
    if (project) {
      title.textContent = 'Edit Project';
      document.getElementById('projectName').value = project.name;
      document.getElementById('projectDescription').value = project.description || '';
      document.getElementById('projectDeadline').value = project.deadline || '';
      document.getElementById('projectCategory').value = project.category || '';
      modal.dataset.editId = project.id;
    } else {
      title.textContent = 'New Project';
      document.getElementById('projectName').value = '';
      document.getElementById('projectDescription').value = '';
      document.getElementById('projectDeadline').value = '';
      document.getElementById('projectCategory').value = '';
      delete modal.dataset.editId;
    }
    
    modal.classList.add('active');
    document.getElementById('projectName').focus();
  }

  hideProjectModal() {
    const modal = document.getElementById('projectModal');
    modal.classList.remove('active');
  }

  saveProject() {
    const name = document.getElementById('projectName').value.trim();
    const description = document.getElementById('projectDescription').value.trim();
    const deadline = document.getElementById('projectDeadline').value;
    const category = document.getElementById('projectCategory').value.trim();

    if (!name) {
      this.notificationManager.show('Project name is required', 'warning');
      return;
    }

    try {
      const projectData = { name, description, deadline, category };
      const modal = document.getElementById('projectModal');
      
      if (modal.dataset.editId) {
        this.projectManager.updateProject(modal.dataset.editId, projectData);
        this.notificationManager.show('Project updated successfully', 'success');
      } else {
        this.projectManager.createProject(projectData);
        this.notificationManager.show('Project created successfully', 'success');
      }
      
      this.hideProjectModal();
      this.render();
      this.sendOverlayUpdate();
    } catch (error) {
      this.notificationManager.show('Failed to save project', 'error');
    }
  }

  showDeleteModal(project) {
    this.currentProjectToDelete = project;
    document.getElementById('deleteProjectName').textContent = project.name;
    document.getElementById('deleteModal').classList.add('active');
  }

  hideDeleteModal() {
    document.getElementById('deleteModal').classList.remove('active');
    this.currentProjectToDelete = null;
  }

  confirmDelete() {
    if (this.currentProjectToDelete) {
      try {
        this.projectManager.deleteProject(this.currentProjectToDelete.id);
        this.notificationManager.show('Project deleted', 'success');
        this.hideDeleteModal();
        this.render();
        this.sendOverlayUpdate();
      } catch (error) {
        this.notificationManager.show('Failed to delete project', 'error');
      }
    }
  }

  showSettingsModal() {
    const settings = this.projectManager.dataManager.settings;
    
    document.getElementById('progressStepSelect').value = settings.progressStep;
    document.getElementById('overlayOpacity').value = settings.overlayOpacity;
    document.getElementById('opacityValue').textContent = `${Math.round(settings.overlayOpacity * 100)}%`;
    document.getElementById('overlayPosition').value = settings.overlayPosition;
    document.getElementById('enableSounds').checked = settings.enableSounds;
    document.getElementById('sortOrder').value = settings.sortOrder;
    
    document.getElementById('settingsModal').classList.add('active');
  }

  hideSettingsModal() {
    document.getElementById('settingsModal').classList.remove('active');
  }

  async saveSettings() {
    const settings = {
      theme: this.projectManager.dataManager.settings.theme,
      progressStep: parseInt(document.getElementById('progressStepSelect').value),
      overlayOpacity: parseFloat(document.getElementById('overlayOpacity').value),
      overlayPosition: document.getElementById('overlayPosition').value,
      enableSounds: document.getElementById('enableSounds').checked,
      sortOrder: document.getElementById('sortOrder').value,
      autoStart: this.projectManager.dataManager.settings.autoStart
    };

    await this.settingsManager.saveSettings(settings);
    this.notificationManager.show('Settings saved', 'success');
    this.hideSettingsModal();
    this.render();
  }

  async handleBackup() {
    try {
      await this.projectManager.dataManager.backupData();
    } catch (error) {
      this.notificationManager.show('Backup failed', 'error');
    }
  }

  handleExport() {
    try {
      const csv = this.projectManager.dataManager.exportToCSV();
      const blob = new Blob([csv], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `disciplin-export-${new Date().toISOString().split('T')[0]}.csv`;
      a.click();
      URL.revokeObjectURL(url);
      this.notificationManager.show('Data exported successfully', 'success');
    } catch (error) {
      this.notificationManager.show('Export failed', 'error');
    }
  }

  handleSearch(query) {
    const filteredProjects = this.projectManager.searchProjects(query);
    this.renderProjects(filteredProjects);
  }

  showSortMenu() {
    const currentSort = this.projectManager.dataManager.settings.sortOrder;
    const sortOptions = Object.values(CONSTANTS.SORT_ORDER);
    const currentIndex = sortOptions.indexOf(currentSort);
    const nextIndex = (currentIndex + 1) % sortOptions.length;
    const nextSort = sortOptions[nextIndex];
    
    this.projectManager.dataManager.settings.sortOrder = nextSort;
    this.projectManager.dataManager.saveSettings(this.projectManager.dataManager.settings);
    this.render();
    this.notificationManager.show(`Sorted by: ${nextSort}`, 'info');
  }

  sendOverlayUpdate() {
    const activeProjects = this.projectManager.getProjectsByStatus(CONSTANTS.STATUS.ACTIVE);
    window.electronAPI.sendOverlayData(activeProjects);
  }
}