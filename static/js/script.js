document.addEventListener("DOMContentLoaded", function() {
    console.log("JavaScript Loaded!");

    const messageButton = document.getElementById("messageBtn");
    if (messageButton) {
        messageButton.addEventListener("click", function() {
            alert("Hello! This is a message from JavaScript.");
        });
    }

    // Lessons page sidebar navigation highlighting
    const lessonNavItems = document.querySelectorAll('.lesson-nav-item');
    const lessonSections = document.querySelectorAll('.about-section[id^="lesson-"]');

    if (lessonNavItems.length > 0 && lessonSections.length > 0) {
        // Function to update active state
        function updateActiveNav() {
            let currentSection = '';
            
            lessonSections.forEach(section => {
                const rect = section.getBoundingClientRect();
                if (rect.top <= 150 && rect.bottom >= 150) {
                    currentSection = section.id;
                }
            });

            lessonNavItems.forEach(item => {
                const href = item.getAttribute('href');
                const targetId = href.substring(href.indexOf('#'));
                
                if (targetId === '#' + currentSection) {
                    item.classList.add('active');
                } else {
                    item.classList.remove('active');
                }
            });
        }

        // Update on scroll
        window.addEventListener('scroll', updateActiveNav);
        
        // Update on page load
        updateActiveNav();

        // Smooth scroll for navigation items
        lessonNavItems.forEach(item => {
            item.addEventListener('click', function(e) {
                e.preventDefault();
                const targetId = this.getAttribute('href').substring(1);
                const targetSection = document.getElementById(targetId);
                
                if (targetSection) {
                    const offsetTop = targetSection.offsetTop - 80;
                    window.scrollTo({
                        top: offsetTop,
                        behavior: 'smooth'
                    });
                    
                    // Update active state immediately
                    lessonNavItems.forEach(navItem => navItem.classList.remove('active'));
                    this.classList.add('active');
                }
            });
        });
    }
});
