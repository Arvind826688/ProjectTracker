// Notification Manager - Handles toast notifications
class NotificationManager {
  constructor() {
    this.toast = document.getElementById('toast');
    this.toastMessage = document.getElementById('toastMessage');
    this.currentTimeout = null;
  }

  show(message, type = 'info') {
    if (this.currentTimeout) {
      clearTimeout(this.currentTimeout);
    }

    this.toast.classList.remove('success', 'error', 'warning', 'info');
    this.toast.classList.add(type);
    this.toastMessage.textContent = message;
    this.toast.classList.add('show');
    
    this.currentTimeout = setTimeout(() => {
      this.hide();
    }, CONSTANTS.NOTIFICATION_DURATION);
  }

  hide() {
    this.toast.classList.remove('show');
    if (this.currentTimeout) {
      clearTimeout(this.currentTimeout);
      this.currentTimeout = null;
    }
  }
}