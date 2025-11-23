// Overlay window script
let activeProjects = [];

window.electronAPI.onUpdateOverlay((projects) => {
  activeProjects = projects;
  renderOverlay();
});

function renderOverlay() {
  const container = document.getElementById('overlayProjects');
  const countEl = document.getElementById('overlayCount');
  
  countEl.textContent = `${activeProjects.length}/5`;
  
  if (activeProjects.length === 0) {
    container.innerHTML = '<div class="overlay-empty">No active projects</div>';
    return;
  }
  
  container.innerHTML = activeProjects.map(project => `
    <div class="overlay-item">
      <div class="overlay-item-header">
        <span class="overlay-item-name">${escapeHtml(project.name)}</span>
        <span class="overlay-item-progress">${project.progress}%</span>
      </div>
      <div class="overlay-progress-bar">
        <div class="overlay-progress-fill" style="width: ${project.progress}%"></div>
      </div>
    </div>
  `).join('');
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

renderOverlay();