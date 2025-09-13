// Theme Toggle JavaScript - Making Your UI Fabulously Adaptive! 🌈

// Wait for the DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
  // Initialize theme toggle
  initThemeToggle();
  
  // Add page transition animations
  addPageTransitions();
});

/**
 * Initialize the theme toggle functionality
 */
function initThemeToggle() {
  // Get the theme toggle input
  const themeToggle = document.getElementById('theme-toggle');
  
  if (!themeToggle) {
    console.warn('Theme toggle not found');
    return;
  }
  
  // Check for saved theme preference or default to system preference
  const savedTheme = localStorage.getItem('theme');
  const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  
  // Set initial theme
  if (savedTheme) {
    document.documentElement.setAttribute('data-theme', savedTheme);
    themeToggle.checked = savedTheme === 'dark';
  } else if (systemPrefersDark) {
    document.documentElement.setAttribute('data-theme', 'dark');
    themeToggle.checked = true;
  } else {
    document.documentElement.setAttribute('data-theme', 'light');
    themeToggle.checked = false;
  }
  
  // Add event listener for theme toggle
  themeToggle.addEventListener('change', function() {
    const newTheme = this.checked ? 'dark' : 'light';
    
    // Add transition class for smooth theme change
    document.body.classList.add('theme-transition');
    
    // Update theme
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    
    // Remove transition class after animation completes
    setTimeout(() => {
      document.body.classList.remove('theme-transition');
    }, 300);
    
    // Trigger custom event for theme change
    window.dispatchEvent(new CustomEvent('themeChange', { detail: { theme: newTheme } }));
  });
  
  // Listen for system theme changes
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function(e) {
    // Only update if user hasn't set a preference
    if (!localStorage.getItem('theme')) {
      const newTheme = e.matches ? 'dark' : 'light';
      document.documentElement.setAttribute('data-theme', newTheme);
      themeToggle.checked = e.matches;
      
      // Trigger custom event for theme change
      window.dispatchEvent(new CustomEvent('themeChange', { detail: { theme: newTheme } }));
    }
  });
}

/**
 * Add smooth page transition animations
 */
function addPageTransitions() {
  // Add fade-in animation to main content
  const mainContent = document.querySelector('.container');
  if (mainContent) {
    mainContent.classList.add('fade-in');
  }
  
  // Add stagger animations to cards
  const cards = document.querySelectorAll('.card, .link-card, .stat-card');
  cards.forEach((card, index) => {
    card.style.animationDelay = `${index * 0.1}s`;
    card.classList.add('stagger-item');
  });
  
  // Add hover animations to interactive elements
  addHoverAnimations();
}

/**
 * Add hover animations to interactive elements
 */
function addHoverAnimations() {
  // Add hover effect to buttons
  const buttons = document.querySelectorAll('.btn, .link-card a');
  buttons.forEach(button => {
    button.addEventListener('mouseenter', function() {
      this.classList.add('button-pulse');
    });
    
    button.addEventListener('mouseleave', function() {
      this.classList.remove('button-pulse');
    });
  });
  
  // Add hover effect to cards
  const cards = document.querySelectorAll('.card, .link-card, .stat-card');
  cards.forEach(card => {
    card.addEventListener('mouseenter', function() {
      this.classList.add('card-hover');
    });
    
    card.addEventListener('mouseleave', function() {
      this.classList.remove('card-hover');
    });
  });
  
  // Add ripple effect to buttons
  addRippleEffect();
}

/**
 * Add ripple effect to buttons
 */
function addRippleEffect() {
  const buttons = document.querySelectorAll('.btn, .link-card a');
  
  buttons.forEach(button => {
    button.addEventListener('click', function(e) {
      const ripple = document.createElement('span');
      const rect = this.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height);
      const x = e.clientX - rect.left - size / 2;
      const y = e.clientY - rect.top - size / 2;
      
      ripple.style.width = ripple.style.height = size + 'px';
      ripple.style.left = x + 'px';
      ripple.style.top = y + 'px';
      ripple.classList.add('ripple');
      
      this.appendChild(ripple);
      
      setTimeout(() => {
        ripple.remove();
      }, 600);
    });
  });
}

/**
 * Utility function to check if dark mode is active
 * @returns {boolean} True if dark mode is active
 */
function isDarkMode() {
  return document.documentElement.getAttribute('data-theme') === 'dark';
}

/**
 * Utility function to get current theme
 * @returns {string} Current theme ('light' or 'dark')
 */
function getCurrentTheme() {
  return document.documentElement.getAttribute('data-theme') || 'light';
}

/**
 * Utility function to set theme programmatically
 * @param {string} theme - Theme to set ('light' or 'dark')
 */
function setTheme(theme) {
  const themeToggle = document.getElementById('theme-toggle');
  
  if (theme === 'dark' || theme === 'light') {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
    
    if (themeToggle) {
      themeToggle.checked = theme === 'dark';
    }
    
    // Trigger custom event for theme change
    window.dispatchEvent(new CustomEvent('themeChange', { detail: { theme: theme } }));
  }
}

// Export utility functions for use in other scripts
window.themeUtils = {
  isDarkMode,
  getCurrentTheme,
  setTheme
};

// Add CSS for ripple effect
const style = document.createElement('style');
style.textContent = `
  .ripple {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.6);
    transform: scale(0);
    animation: ripple 0.6s ease-out;
    pointer-events: none;
  }
  
  .theme-transition * {
    transition: background-color 0.3s ease,
                color 0.3s ease,
                border-color 0.3s ease,
                box-shadow 0.3s ease !important;
  }
  
  @keyframes ripple {
    to {
      transform: scale(4);
      opacity: 0;
    }
  }
`;
document.head.appendChild(style);