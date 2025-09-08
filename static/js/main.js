// Dark mode toggle functionality
document.addEventListener('DOMContentLoaded', function() {
    // Initialize dark mode from localStorage or default to light
    const isDark = localStorage.getItem('darkMode') === 'true' || 
                   (!localStorage.getItem('darkMode') && window.matchMedia('(prefers-color-scheme: dark)').matches);
    
    if (isDark) {
        document.documentElement.classList.add('dark');
    }
    
    // Dark mode toggle button
    const darkModeToggle = document.getElementById('dark-mode-toggle');
    if (darkModeToggle) {
        const sunIcon = darkModeToggle.querySelector('.sun-icon');
        const moonIcon = darkModeToggle.querySelector('.moon-icon');
        
        // Update icons based on current mode
        updateDarkModeIcons(isDark);
        
        darkModeToggle.addEventListener('click', function() {
            const isDarkMode = document.documentElement.classList.contains('dark');
            document.documentElement.classList.toggle('dark');
            localStorage.setItem('darkMode', !isDarkMode);
            updateDarkModeIcons(!isDarkMode);
        });
        
        function updateDarkModeIcons(isDark) {
            if (sunIcon && moonIcon) {
                if (isDark) {
                    sunIcon.classList.remove('!hidden');
                    moonIcon.classList.add('!hidden');
                } else {
                    sunIcon.classList.add('!hidden');
                    moonIcon.classList.remove('!hidden');
                }
            }
        }
    }
});

// Mobile menu toggle
document.addEventListener('DOMContentLoaded', function() {
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    
    if (mobileMenuButton && mobileMenu) {
        mobileMenuButton.addEventListener('click', function() {
            const isOpen = mobileMenu.classList.contains('hidden');
            mobileMenu.classList.toggle('hidden');
            
            // Update button aria-expanded attribute
            mobileMenuButton.setAttribute('aria-expanded', isOpen);
        });
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!mobileMenuButton.contains(e.target) && !mobileMenu.contains(e.target)) {
                mobileMenu.classList.add('hidden');
                mobileMenuButton.setAttribute('aria-expanded', 'false');
            }
        });
    }
});

// User dropdown menu toggle
document.addEventListener('DOMContentLoaded', function() {
    const userMenuButton = document.getElementById('user-menu-button');
    const userMenuDropdown = document.getElementById('user-menu-dropdown');
    const userMenuChevron = document.getElementById('user-menu-chevron');
    
    console.log('User menu elements found:', {
        button: !!userMenuButton,
        dropdown: !!userMenuDropdown,
        chevron: !!userMenuChevron
    });
    
    if (userMenuButton && userMenuDropdown) {
        let hoverTimeout;
        
        function openUserDropdown() {
            clearTimeout(hoverTimeout);
            userMenuDropdown.style.opacity = '1';
            userMenuDropdown.style.visibility = 'visible';
            userMenuDropdown.style.transform = 'scale(1)';
            userMenuButton.setAttribute('aria-expanded', 'true');
            
            if (userMenuChevron) {
                userMenuChevron.style.transform = 'rotate(180deg)';
            }
            console.log('Dropdown opened');
        }
        
        function closeUserDropdown() {
            userMenuDropdown.style.opacity = '0';
            userMenuDropdown.style.visibility = 'hidden';
            userMenuDropdown.style.transform = 'scale(0.95)';
            userMenuButton.setAttribute('aria-expanded', 'false');
            
            if (userMenuChevron) {
                userMenuChevron.style.transform = 'rotate(0deg)';
            }
            console.log('Dropdown closed');
        }
        
        function delayedCloseDropdown() {
            hoverTimeout = setTimeout(closeUserDropdown, 150);
        }
        
        // Click functionality
        userMenuButton.addEventListener('click', function(e) {
            e.stopPropagation();
            const isOpen = !userMenuDropdown.classList.contains('opacity-0');
            
            if (isOpen) {
                closeUserDropdown();
            } else {
                openUserDropdown();
            }
        });
        
        // Hover functionality
        userMenuButton.addEventListener('mouseenter', function() {
            openUserDropdown();
        });
        
        userMenuButton.addEventListener('mouseleave', function() {
            delayedCloseDropdown();
        });
        
        userMenuDropdown.addEventListener('mouseenter', function() {
            clearTimeout(hoverTimeout);
        });
        
        userMenuDropdown.addEventListener('mouseleave', function() {
            delayedCloseDropdown();
        });
        
        // Close dropdown when clicking outside
        document.addEventListener('click', function(e) {
            if (!userMenuButton.contains(e.target) && !userMenuDropdown.contains(e.target)) {
                closeUserDropdown();
            }
        });
        
        // Close dropdown on escape key
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                closeUserDropdown();
            }
        });
    } else {
        console.log('User menu elements not found - user might not be authenticated');
    }
});

// Search functionality with debouncing
let searchTimeout;
document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(function() {
                // Here you can add live search functionality
                console.log('Search:', searchInput.value);
            }, 300);
        });
    }
});

// Smooth scroll for anchor links
document.addEventListener('DOMContentLoaded', function() {
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href === '#') return;
            
            e.preventDefault();
            const target = document.querySelector(href);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

// Tool card hover effects and analytics tracking
document.addEventListener('DOMContentLoaded', function() {
    const toolCards = document.querySelectorAll('.tool-card');
    toolCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-4px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
        
        // Track clicks on tool links
        const toolLink = card.querySelector('a[data-tool-slug]');
        if (toolLink) {
            toolLink.addEventListener('click', function() {
                const toolSlug = this.getAttribute('data-tool-slug');
                // Here you can send analytics data
                console.log('Tool clicked:', toolSlug);
            });
        }
    });
});

// Form validation enhancement
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form[data-validation="true"]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            let isValid = true;
            
            // Get all form fields (input, select, textarea)
            const formFields = form.querySelectorAll('input:not([type="hidden"]), select, textarea');
            
            formFields.forEach(field => {
                // Skip validation for specific fields that should be handled by Django
                if (field.name === 'csrfmiddlewaretoken') return;
                
                // For checkbox fields (like terms agreement)
                if (field.type === 'checkbox' && field.hasAttribute('required')) {
                    if (!field.checked) {
                        isValid = false;
                        field.classList.add('border-red-500');
                        // Show error message
                        showFieldError(field, 'This field is required');
                    }
                }
                
                // For text fields, check if they have Django required attribute or are empty
                else if (['text', 'email', 'password'].includes(field.type)) {
                    // Only validate if explicitly required or if it's a Django form field that's empty
                    if (field.hasAttribute('required') && !field.value.trim()) {
                        isValid = false;
                        field.classList.add('border-red-500');
                    }
                }
                
                // Remove error class after user starts typing/changing
                field.addEventListener('input', function() {
                    this.classList.remove('border-red-500');
                    hideFieldError(this);
                }, { once: true });
                
                field.addEventListener('change', function() {
                    this.classList.remove('border-red-500');
                    hideFieldError(this);
                }, { once: true });
            });
            
            if (!isValid) {
                e.preventDefault();
                // Scroll to first error field
                const firstError = form.querySelector('.border-red-500');
                if (firstError) {
                    firstError.scrollIntoView({
                        behavior: 'smooth',
                        block: 'center'
                    });
                    firstError.focus();
                }
            }
        });
    });
});

// Helper functions for field validation
function showFieldError(field, message) {
    const errorId = field.id + '_error';
    let errorEl = document.getElementById(errorId);
    
    if (!errorEl) {
        errorEl = document.createElement('div');
        errorEl.id = errorId;
        errorEl.className = 'text-red-600 text-sm mt-1 flex items-center';
        errorEl.innerHTML = `<i class="fas fa-exclamation-triangle mr-1"></i>${message}`;
        field.parentNode.appendChild(errorEl);
    }
}

function hideFieldError(field) {
    const errorId = field.id + '_error';
    const errorEl = document.getElementById(errorId);
    if (errorEl) {
        errorEl.remove();
    }
}

// Loading states for buttons (non-form buttons only)
document.addEventListener('DOMContentLoaded', function() {
    // Only apply to buttons that are NOT submit buttons to avoid interfering with forms
    const loadingButtons = document.querySelectorAll('.btn-loading:not([type="submit"])');
    loadingButtons.forEach(button => {
        button.addEventListener('click', function() {
            this.classList.add('opacity-75', 'cursor-not-allowed');
            this.disabled = true;
            
            // Add spinner
            const spinner = document.createElement('div');
            spinner.classList.add('spinner', 'mr-2');
            this.insertBefore(spinner, this.firstChild);
            
            // Reset after timeout
            setTimeout(() => {
                this.classList.remove('opacity-75', 'cursor-not-allowed');
                this.disabled = false;
                const spinnerEl = this.querySelector('.spinner');
                if (spinnerEl) {
                    spinnerEl.remove();
                }
            }, 5000);
        });
    });
});

// Notification system
window.showNotification = function(message, type = 'info', duration = 5000) {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 max-w-sm p-4 rounded-lg shadow-lg transform transition-all duration-300 translate-x-full opacity-0`;
    
    const typeClasses = {
        'success': 'bg-green-500 text-white',
        'error': 'bg-red-500 text-white',
        'warning': 'bg-yellow-500 text-black',
        'info': 'bg-blue-500 text-white'
    };
    
    notification.classList.add(...typeClasses[type].split(' '));
    notification.innerHTML = `
        <div class="flex items-center justify-between">
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" class="ml-4 text-lg font-bold">&times;</button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.classList.remove('translate-x-full', 'opacity-0');
    }, 100);
    
    // Auto remove
    if (duration > 0) {
        setTimeout(() => {
            notification.classList.add('translate-x-full', 'opacity-0');
            setTimeout(() => {
                if (notification.parentElement) {
                    notification.remove();
                }
            }, 300);
        }, duration);
    }
};

// Initialize tooltips (if you want to add tooltip library later)
document.addEventListener('DOMContentLoaded', function() {
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(element => {
        element.addEventListener('mouseenter', function() {
            const tooltip = this.getAttribute('data-tooltip');
            // Simple tooltip implementation
            const tooltipEl = document.createElement('div');
            tooltipEl.className = 'absolute z-50 px-2 py-1 text-sm text-white bg-black rounded-md -top-8 left-1/2 transform -translate-x-1/2';
            tooltipEl.textContent = tooltip;
            this.style.position = 'relative';
            this.appendChild(tooltipEl);
        });
        
        element.addEventListener('mouseleave', function() {
            const tooltip = this.querySelector('.absolute.z-50');
            if (tooltip) {
                tooltip.remove();
            }
        });
    });
});

// Copy to clipboard functionality
window.copyToClipboard = function(text) {
    navigator.clipboard.writeText(text).then(function() {
        showNotification('Copied to clipboard!', 'success', 2000);
    }).catch(function(err) {
        console.error('Failed to copy: ', err);
        showNotification('Failed to copy', 'error', 2000);
    });
};
