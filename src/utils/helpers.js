// Helper utility functions
const Helpers = {
  
  // Generate unique ID
  generateId() {
    return `project_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  },
  
  // Format date
  formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      year: 'numeric', 
      month: 'short', 
      day: 'numeric' 
    });
  },
  
  // Check if deadline is overdue
  isOverdue(deadline) {
    if (!deadline) return false;
    return new Date(deadline) < new Date();
  },
  
  // Calculate days until deadline
  daysUntilDeadline(deadline) {
    if (!deadline) return null;
    const today = new Date();
    const deadlineDate = new Date(deadline);
    const diff = Math.ceil((deadlineDate - today) / (1000 * 60 * 60 * 24));
    return diff;
  },
  
  // Escape HTML to prevent XSS
  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  },
  
  // Debounce function
  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  },
  
  // Get status from progress
  getStatusFromProgress(progress) {
    if (progress === 0) return CONSTANTS.STATUS.UPCOMING;
    if (progress === 100) return CONSTANTS.STATUS.COMPLETED;
    return CONSTANTS.STATUS.ACTIVE;
  },
  
  // Sort projects
  sortProjects(projects, sortOrder) {
    const sorted = [...projects];
    
    switch(sortOrder) {
      case CONSTANTS.SORT_ORDER.NAME:
        return sorted.sort((a, b) => a.name.localeCompare(b.name));
      
      case CONSTANTS.SORT_ORDER.PROGRESS:
        return sorted.sort((a, b) => b.progress - a.progress);
      
      case CONSTANTS.SORT_ORDER.DEADLINE:
        return sorted.sort((a, b) => {
          if (!a.deadline) return 1;
          if (!b.deadline) return -1;
          return new Date(a.deadline) - new Date(b.deadline);
        });
      
      case CONSTANTS.SORT_ORDER.CREATED:
        return sorted.sort((a, b) => new Date(b.createdDate) - new Date(a.createdDate));
      
      case CONSTANTS.SORT_ORDER.MANUAL:
      default:
        return sorted.sort((a, b) => a.sortOrder - b.sortOrder);
    }
  }
};