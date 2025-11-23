// Celebration Manager - Handles celebration animations
class CelebrationManager {
  constructor() {
    this.container = document.getElementById('celebrationContainer');
  }

  celebrate() {
    this.createConfetti();
    this.createFireworks();
  }

  createConfetti() {
    const colors = ['#6366F1', '#8B5CF6', '#10B981', '#F59E0B', '#EF4444'];
    const confettiCount = 50;

    for (let i = 0; i < confettiCount; i++) {
      const confetti = document.createElement('div');
      confetti.style.position = 'absolute';
      confetti.style.width = '10px';
      confetti.style.height = '10px';
      confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
      confetti.style.left = Math.random() * 100 + '%';
      confetti.style.top = '-20px';
      confetti.style.borderRadius = '50%';
      confetti.style.opacity = '1';
      confetti.style.pointerEvents = 'none';
      
      this.container.appendChild(confetti);

      const duration = 2000 + Math.random() * 1000;
      const rotation = Math.random() * 360;
      const offsetX = (Math.random() - 0.5) * 200;

      confetti.animate([
        { 
          transform: `translateY(0) rotate(0deg) translateX(0)`,
          opacity: 1 
        },
        { 
          transform: `translateY(${window.innerHeight + 20}px) rotate(${rotation}deg) translateX(${offsetX}px)`,
          opacity: 0 
        }
      ], {
        duration: duration,
        easing: 'cubic-bezier(0.25, 0.46, 0.45, 0.94)'
      }).onfinish = () => {
        confetti.remove();
      };
    }
  }

  createFireworks() {
    const fireworkCount = 3;
    
    for (let i = 0; i < fireworkCount; i++) {
      setTimeout(() => {
        this.createSingleFirework();
      }, i * 400);
    }
  }

  createSingleFirework() {
    const x = 20 + Math.random() * 60;
    const y = 20 + Math.random() * 40;
    const particleCount = 20;
    const colors = ['#6366F1', '#8B5CF6', '#10B981', '#F59E0B'];

    for (let i = 0; i < particleCount; i++) {
      const particle = document.createElement('div');
      particle.style.position = 'absolute';
      particle.style.width = '4px';
      particle.style.height = '4px';
      particle.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
      particle.style.left = x + '%';
      particle.style.top = y + '%';
      particle.style.borderRadius = '50%';
      particle.style.pointerEvents = 'none';
      
      this.container.appendChild(particle);

      const angle = (Math.PI * 2 * i) / particleCount;
      const velocity = 100 + Math.random() * 100;
      const tx = Math.cos(angle) * velocity;
      const ty = Math.sin(angle) * velocity;

      particle.animate([
        { 
          transform: `translate(0, 0)`,
          opacity: 1 
        },
        { 
          transform: `translate(${tx}px, ${ty}px)`,
          opacity: 0 
        }
      ], {
        duration: 1000,
        easing: 'cubic-bezier(0.25, 0.46, 0.45, 0.94)'
      }).onfinish = () => {
        particle.remove();
      };
    }
  }
}