// Settings Manager - Handles application settings
class SettingsManager {
  constructor(dataManager) {
    this.dataManager = dataManager;
  }

  applySettings(settings) {
    document.body.dataset.theme = settings.theme;
    this.updateThemeIcon(settings.theme);
  }

  toggleTheme() {
    const currentTheme = this.dataManager.settings.theme;
    const newTheme = currentTheme === CONSTANTS.THEME.DARK 
      ? CONSTANTS.THEME.LIGHT 
      : CONSTANTS.THEME.DARK;
    
    this.dataManager.settings.theme = newTheme;
    this.dataManager.saveSettings(this.dataManager.settings);
    
    document.body.dataset.theme = newTheme;
    this.updateThemeIcon(newTheme);
  }

  updateThemeIcon(theme) {
    const icon = document.getElementById('themeIcon');
    if (theme === CONSTANTS.THEME.DARK) {
      icon.innerHTML = '<circle cx="10" cy="10" r="5"/>';
    } else {
      icon.innerHTML = '<circle cx="10" cy="10" r="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 2v2M10 16v2M18 10h-2M4 10H2M15.66 4.34l-1.41 1.41M5.75 14.25l-1.41 1.41M15.66 15.66l-1.41-1.41M5.75 5.75L4.34 4.34"/>';
    }
  }

  async saveSettings(settings) {
    await this.dataManager.saveSettings(settings);
    this.applySettings(settings);
  }

  getSettings() {
    return this.dataManager.settings;
  }
}