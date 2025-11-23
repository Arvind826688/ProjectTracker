// Project Manager - Handles project operations and business logic
class ProjectManager {
  constructor(dataManager) {
    this.dataManager = dataManager;
    this.currentEditingId = null;
  }

  createProject(projectData) {
    if (!projectData.name || projectData.name.trim() === '') {
      throw new Error('Project name is required');
    }

    const project = this.dataManager.addProject(projectData);
    return project;
  }

  updateProject(id, updates) {
    const project = this.dataManager.updateProject(id, updates);
    if (!project) {
      throw new Error('Project not found');
    }
    return project;
  }

  deleteProject(id) {
    const success = this.dataManager.deleteProject(id);
    if (!success) {
      throw new Error('Project not found');
    }
    return success;
  }

  updateProgress(id, delta) {
    const project = this.dataManager.getProject(id);
    if (!project) return null;

    const oldProgress = project.progress;
    let newProgress = oldProgress + delta;

    newProgress = Math.max(CONSTANTS.MIN_PROGRESS, Math.min(CONSTANTS.MAX_PROGRESS, newProgress));

    if (oldProgress === 0 && newProgress > 0) {
      if (!this.dataManager.canActivateProject()) {
        throw new Error('ACTIVE_LIMIT_REACHED');
      }
    }

    const updated = this.dataManager.updateProject(id, { progress: newProgress });
    
    return {
      project: updated,
      completed: oldProgress < 100 && newProgress === 100,
      reactivated: oldProgress === 100 && newProgress < 100
    };
  }

  incrementProgress(id, step) {
    return this.updateProgress(id, step);
  }

  decrementProgress(id, step) {
    return this.updateProgress(id, -step);
  }

  getAllProjects(sortOrder = null) {
    const order = sortOrder || this.dataManager.settings?.sortOrder || CONSTANTS.SORT_ORDER.MANUAL;
    return Helpers.sortProjects(this.dataManager.projects, order);
  }

  getProjectsByStatus(status) {
    const projects = this.dataManager.getProjectsByStatus(status);
    const order = this.dataManager.settings?.sortOrder || CONSTANTS.SORT_ORDER.MANUAL;
    return Helpers.sortProjects(projects, order);
  }

  searchProjects(query) {
    if (!query || query.trim() === '') {
      return this.getAllProjects();
    }

    const lowercaseQuery = query.toLowerCase();
    return this.dataManager.projects.filter(project => 
      project.name.toLowerCase().includes(lowercaseQuery) ||
      (project.description && project.description.toLowerCase().includes(lowercaseQuery)) ||
      (project.category && project.category.toLowerCase().includes(lowercaseQuery))
    );
  }

  reorderProjects(projectIds) {
    projectIds.forEach((id, index) => {
      this.dataManager.updateProject(id, { sortOrder: index });
    });
  }

  getStatistics() {
    const projects = this.dataManager.projects;
    
    return {
      total: projects.length,
      upcoming: this.dataManager.getProjectsByStatus(CONSTANTS.STATUS.UPCOMING).length,
      active: this.dataManager.getProjectsByStatus(CONSTANTS.STATUS.ACTIVE).length,
      completed: this.dataManager.getProjectsByStatus(CONSTANTS.STATUS.COMPLETED).length,
      overdue: projects.filter(p => 
        p.deadline && 
        p.progress < 100 && 
        Helpers.isOverdue(p.deadline)
      ).length
    };
  }
}