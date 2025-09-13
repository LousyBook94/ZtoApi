// Table of Contents Functionality for Documentation Page 📑

document.addEventListener('DOMContentLoaded', () => {
  // Initialize TOC functionality
  initTOC();
  
  // Initialize mobile TOC toggle
  initMobileTOC();
  
  // Initialize smooth scrolling
  initSmoothScrolling();
  
  // Initialize active section highlighting
  initActiveSectionHighlighting();
});

// Initialize TOC functionality
function initTOC() {
  const tocLinks = document.querySelectorAll('.toc a');
  
  tocLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      
      const targetId = link.getAttribute('href');
      if (targetId === '#') return;
      
      const targetElement = document.querySelector(targetId);
      if (targetElement) {
        // Smooth scroll to target
        targetElement.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
        
        // Update URL without jumping
        history.pushState(null, '', targetId);
        
        // Update active state
        updateActiveTOCItem(targetId);
      }
    });
  });
}

// Initialize mobile TOC toggle
function initMobileTOC() {
  const toc = document.querySelector('.toc');
  const tocHeading = toc?.querySelector('h2');
  
  if (tocHeading) {
    tocHeading.addEventListener('click', () => {
      toc.classList.toggle('collapsed');
    });
    
    // Set initial state for mobile
    if (window.innerWidth <= 768) {
      toc.classList.add('collapsed');
    }
  }
  
  // Handle window resize
  window.addEventListener('resize', () => {
    if (window.innerWidth > 768) {
      toc?.classList.remove('collapsed');
    } else {
      toc?.classList.add('collapsed');
    }
  });
}

// Initialize smooth scrolling
function initSmoothScrolling() {
  // Add smooth scrolling behavior to the document
  document.documentElement.style.scrollBehavior = 'smooth';
}

// Initialize active section highlighting
function initActiveSectionHighlighting() {
  const sections = document.querySelectorAll('.section');
  const tocLinks = document.querySelectorAll('.toc a');
  
  // Set initial active state based on URL hash
  const currentHash = window.location.hash;
  if (currentHash) {
    updateActiveTOCItem(currentHash);
  } else {
    // Set first item as active by default
    updateActiveTOCItem('#overview');
  }
  
  // Update active state on scroll
  let scrollTimeout;
  window.addEventListener('scroll', () => {
    clearTimeout(scrollTimeout);
    scrollTimeout = setTimeout(() => {
      updateActiveSectionOnScroll(sections, tocLinks);
    }, 100);
  });
  
  // Update active state on hash change
  window.addEventListener('hashchange', () => {
    const hash = window.location.hash;
    updateActiveTOCItem(hash);
  });
}

// Update active TOC item
function updateActiveTOCItem(targetId) {
  const tocLinks = document.querySelectorAll('.toc a');
  const tocItems = document.querySelectorAll('.toc li');
  
  tocLinks.forEach(link => {
    link.classList.remove('active');
    if (link.getAttribute('href') === targetId) {
      link.classList.add('active');
    }
  });
  
  tocItems.forEach(item => {
    item.classList.remove('active');
    const link = item.querySelector('a');
    if (link && link.getAttribute('href') === targetId) {
      item.classList.add('active');
    }
  });
}

// Update active section on scroll
function updateActiveSectionOnScroll(sections, tocLinks) {
  const scrollPosition = window.scrollY + 100;
  
  sections.forEach(section => {
    const sectionTop = section.offsetTop;
    const sectionHeight = section.offsetHeight;
    const sectionId = `#${section.id}`;
    
    if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
      updateActiveTOCItem(sectionId);
    }
  });
}

// Enhanced copy to clipboard functionality
function copyToClipboard(text) {
  // Use the modern Clipboard API if available
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(() => {
      showCopyFeedback();
    }).catch(err => {
      console.error('Failed to copy text: ', err);
      fallbackCopyToClipboard(text);
    });
  } else {
    // Fallback for older browsers
    fallbackCopyToClipboard(text);
  }
}

// Fallback copy to clipboard method
function fallbackCopyToClipboard(text) {
  const textArea = document.createElement('textarea');
  textArea.value = text;
  
  // Make the textarea out of viewport
  textArea.style.position = 'fixed';
  textArea.style.left = '-999999px';
  textArea.style.top = '-999999px';
  document.body.appendChild(textArea);
  
  try {
    textArea.focus();
    textArea.select();
    const successful = document.execCommand('copy');
    if (successful) {
      showCopyFeedback();
    } else {
      console.error('Unable to copy text');
    }
  } catch (err) {
    console.error('Failed to copy text: ', err);
  }
  
  document.body.removeChild(textArea);
}

// Show copy feedback
function showCopyFeedback() {
  const button = event.target.closest('.copy-button');
  if (button) {
    const originalText = button.textContent;
    button.textContent = 'Copied!';
    button.classList.add('copied');
    
    // Reset the button text after a delay
    setTimeout(() => {
      button.textContent = originalText;
      button.classList.remove('copied');
    }, 2000);
  }
}

// Make functions available globally for inline onclick handlers
window.copyToClipboard = copyToClipboard;