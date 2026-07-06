document.addEventListener('DOMContentLoaded', function () {
  // === Theme Toggle (Light / Dark Mode) ===
  const themeToggle = document.getElementById('theme-toggle');
  const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)');
  
  // Retrieve saved theme preference, or fall back to light theme
  const savedTheme = localStorage.getItem('theme');
  if (savedTheme) {
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
  } else {
    document.documentElement.setAttribute('data-theme', 'light');
    updateThemeIcon('light');
  }
  
  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      const currentTheme = document.documentElement.getAttribute('data-theme');
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', newTheme);
      localStorage.setItem('theme', newTheme);
      updateThemeIcon(newTheme);
    });
  }
  
  function updateThemeIcon(theme) {
    const icon = document.querySelector('#theme-toggle i');
    if (icon) {
      if (theme === 'dark') {
        icon.className = 'fas fa-sun';
      } else {
        icon.className = 'fas fa-moon';
      }
    }
  }

  // === Mobile Sidebar Toggle ===
  const toggleSidebarBtn = document.getElementById('toggle-sidebar');
  const sidebar = document.querySelector('.glass-sidebar');
  
  if (toggleSidebarBtn && sidebar) {
    toggleSidebarBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      sidebar.classList.toggle('active');
    });
    
    // Close sidebar when clicking outside of it on mobile
    document.addEventListener('click', function (e) {
      if (window.innerWidth <= 991 && sidebar.classList.contains('active') && !sidebar.contains(e.target) && e.target !== toggleSidebarBtn) {
        sidebar.classList.remove('active');
      }
    });
  }

  // === Star Rating Interactivity (Feedback Form) ===
  const stars = document.querySelectorAll('.star-rating-select i');
  const ratingInput = document.getElementById('rating-value');
  
  if (stars.length > 0 && ratingInput) {
    stars.forEach(star => {
      star.addEventListener('mouseover', function () {
        const rating = this.getAttribute('data-value');
        highlightStars(rating);
      });
      
      star.addEventListener('mouseout', function () {
        const currentRating = ratingInput.value || 0;
        highlightStars(currentRating);
      });
      
      star.addEventListener('click', function () {
        const rating = this.getAttribute('data-value');
        ratingInput.value = rating;
        highlightStars(rating);
      });
    });
    
    function highlightStars(count) {
      stars.forEach(star => {
        const val = star.getAttribute('data-value');
        if (val <= count) {
          star.className = 'fas fa-star text-warning';
        } else {
          star.className = 'far fa-star';
        }
      });
    }
  }

  // === Auto-dismiss Alerts ===
  const alerts = document.querySelectorAll('.django-alerts .alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      // Fade out effect
      alert.style.transition = 'opacity 0.5s ease';
      alert.style.opacity = '0';
      setTimeout(() => {
        alert.remove();
      }, 500);
    }, 4000);
  });
});
