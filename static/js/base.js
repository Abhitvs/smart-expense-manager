/**
 * Smart Expense Manager - Base JavaScript
 * Core functionality for the application
 */

// Global App Object
window.SEM = {
    // Configuration
    config: {
        baseUrl: window.location.origin,
        apiUrl: '/api',
        csrfToken: document.querySelector('[name=csrfmiddlewaretoken]')?.value || '',
        toastDuration: 5000,
        searchDelay: 300,
    },
    
    // Utilities
    utils: {},
    
    // Components
    components: {},
    
    // Event handlers
    events: {},
    
    // API helpers
    api: {}
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    SEM.init();
});

/**
 * Main initialization function
 */
SEM.init = function() {
    console.log('🚀 Smart Expense Manager initialized');
    
    // Hide page loader
    SEM.hidePageLoader();
    
    // Initialize components
    SEM.initSidebar();
    SEM.initSearch();
    SEM.initNotifications();
    SEM.initTooltips();
    SEM.initModals();
    SEM.initFAB();
    
    // Setup global event listeners
    SEM.setupGlobalEvents();
    
    // Initialize page-specific functionality
    SEM.initPageSpecific();
};

/**
 * Hide page loader with animation
 */
SEM.hidePageLoader = function() {
    const loader = document.getElementById('page-loader');
    if (loader) {
        setTimeout(() => {
            loader.classList.add('hidden');
            setTimeout(() => {
                loader.style.display = 'none';
            }, 300);
        }, 100);
    }
};

/**
 * Initialize sidebar functionality
 */
SEM.initSidebar = function() {
    const sidebar = document.getElementById('sidebar');
    const sidebarOverlay = document.getElementById('sidebar-overlay');
    const sidebarToggleMobile = document.getElementById('sidebar-toggle-mobile');
    const sidebarToggleDesktop = document.getElementById('sidebar-toggle-desktop');
    const bodyEl = document.body;
    
    function applyCollapsedState(isCollapsed) {
        if (!sidebar) return;
        if (isCollapsed) {
            sidebar.classList.add('collapsed');
            bodyEl.classList.add('sidebar-collapsed');
        } else {
            sidebar.classList.remove('collapsed');
            bodyEl.classList.remove('sidebar-collapsed');
        }
    }
    
    // Restore persisted state (desktop)
    const persisted = localStorage.getItem('sidebar-collapsed');
    if (persisted !== null) {
        applyCollapsedState(persisted === 'true');
    }
    
    // Mobile sidebar toggle
    if (sidebarToggleMobile) {
        sidebarToggleMobile.addEventListener('click', function() {
            SEM.toggleSidebar();
        });
    }
    
    // Desktop sidebar toggle
    if (sidebarToggleDesktop) {
        sidebarToggleDesktop.addEventListener('click', function() {
            SEM.toggleSidebarCollapse();
        });
    }
    
    // Overlay click to close sidebar
    if (sidebarOverlay) {
        sidebarOverlay.addEventListener('click', function() {
            SEM.closeSidebar();
        });
    }
    
    // Handle resize events
    window.addEventListener('resize', function() {
        if (window.innerWidth >= 992) {
            SEM.closeSidebar();
        }
    });
};

/**
 * Toggle sidebar visibility (mobile)
 */
SEM.toggleSidebar = function() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebar-overlay');
    
    if (sidebar && overlay) {
        sidebar.classList.toggle('show');
        overlay.classList.toggle('show');
        document.body.classList.toggle('sidebar-open');
    }
};

/**
 * Close sidebar (mobile)
 */
SEM.closeSidebar = function() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebar-overlay');
    
    if (sidebar && overlay) {
        sidebar.classList.remove('show');
        overlay.classList.remove('show');
        document.body.classList.remove('sidebar-open');
    }
};

/**
 * Toggle sidebar collapse (desktop)
 */
SEM.toggleSidebarCollapse = function() {
    const sidebar = document.getElementById('sidebar');
    const bodyEl = document.body;
    const mainContent = document.getElementById('main-content');
    
    if (sidebar && mainContent) {
        sidebar.classList.toggle('collapsed');
        const isCollapsed = sidebar.classList.contains('collapsed');
        // Reflect on body for CSS-driven layout
        if (isCollapsed) {
            bodyEl.classList.add('sidebar-collapsed');
        } else {
            bodyEl.classList.remove('sidebar-collapsed');
        }
        localStorage.setItem('sidebar-collapsed', isCollapsed);
    }
};

/**
 * Initialize search functionality
 */
SEM.initSearch = function() {
    const globalSearch = document.getElementById('global-search');
    const mobileSearchToggle = document.getElementById('mobile-search-toggle');
    const mobileSearchBar = document.getElementById('mobile-search-bar');
    const mobileSearchInput = document.getElementById('mobile-search-input');
    const mobileSearchClose = document.getElementById('mobile-search-close');
    
    let searchTimeout;
    
    // Global search
    if (globalSearch) {
        globalSearch.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                SEM.performSearch(this.value);
            }, SEM.config.searchDelay);
        });
    }
    
    // Mobile search toggle
    if (mobileSearchToggle && mobileSearchBar) {
        mobileSearchToggle.addEventListener('click', function() {
            mobileSearchBar.classList.add('show');
            mobileSearchInput?.focus();
        });
    }
    
    // Mobile search close
    if (mobileSearchClose && mobileSearchBar) {
        mobileSearchClose.addEventListener('click', function() {
            mobileSearchBar.classList.remove('show');
            mobileSearchInput.value = '';
        });
    }
    
    // Mobile search input
    if (mobileSearchInput) {
        mobileSearchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                SEM.performSearch(this.value);
            }, SEM.config.searchDelay);
        });
    }
};

/**
 * Perform search operation
 */
SEM.performSearch = function(query) {
    if (query.length < 2) {
        SEM.clearSearchResults();
        return;
    }
    
    console.log('🔍 Searching for:', query);
    
    // TODO: Implement actual search API call
    // This is a placeholder for search functionality
    SEM.api.get('/search/', { q: query })
        .then(response => {
            SEM.displaySearchResults(response.data);
        })
        .catch(error => {
            console.error('Search error:', error);
        });
};

/**
 * Clear search results
 */
SEM.clearSearchResults = function() {
    // TODO: Implement search results clearing
    console.log('🧹 Clearing search results');
};

/**
 * Display search results
 */
SEM.displaySearchResults = function(results) {
    // TODO: Implement search results display
    console.log('📋 Displaying search results:', results);
};

/**
 * Initialize notifications
 */
SEM.initNotifications = function() {
    const markAllReadBtn = document.getElementById('mark-all-read');
    
    if (markAllReadBtn) {
        markAllReadBtn.addEventListener('click', function() {
            SEM.markAllNotificationsRead();
        });
    }
    
    // Initialize notification items
    document.querySelectorAll('.notification-item.unread').forEach(item => {
        item.addEventListener('click', function() {
            SEM.markNotificationRead(this);
        });
    });
    
    // Check for new notifications periodically
    setInterval(() => {
        SEM.checkNewNotifications();
    }, 30000); // Check every 30 seconds
};

/**
 * Mark all notifications as read
 */
SEM.markAllNotificationsRead = function() {
    SEM.api.post('/api/notifications/mark-all-read/')
        .then(() => {
            document.querySelectorAll('.notification-item.unread').forEach(item => {
                item.classList.remove('unread');
            });
            SEM.updateNotificationBadge(0);
            SEM.showToast('All notifications marked as read', 'success');
        })
        .catch(error => {
            console.error('Error marking notifications as read:', error);
            SEM.showToast('Failed to mark notifications as read', 'error');
        });
};

/**
 * Mark single notification as read
 */
SEM.markNotificationRead = function(element) {
    const notificationId = element.dataset.notificationId;
    
    if (notificationId && element.classList.contains('unread')) {
        SEM.api.post(`/api/notifications/${notificationId}/read/`)
            .then(() => {
                element.classList.remove('unread');
                const currentCount = parseInt(document.getElementById('notification-count')?.textContent || '0');
                SEM.updateNotificationBadge(Math.max(0, currentCount - 1));
            })
            .catch(error => {
                console.error('Error marking notification as read:', error);
            });
    }
};

/**
 * Check for new notifications
 */
SEM.checkNewNotifications = function() {
    // TODO: Implement when notifications API is ready
    // SEM.api.get('/api/notifications/unread-count/')
    //     .then(response => {
    //         const count = response.data.count;
    //         SEM.updateNotificationBadge(count);
    //     })
    //     .catch(error => {
    //         console.error('Error checking notifications:', error);
    //     });
};

/**
 * Update notification badge
 */
SEM.updateNotificationBadge = function(count) {
    const badge = document.getElementById('notification-count');
    if (badge) {
        if (count > 0) {
            badge.textContent = count > 99 ? '99+' : count;
            badge.style.display = 'inline-block';
        } else {
            badge.style.display = 'none';
        }
    }
};

/**
 * Initialize tooltips
 */
SEM.initTooltips = function() {
    // Initialize Bootstrap tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
};

/**
 * Initialize modals
 */
SEM.initModals = function() {
    // Add event listeners for modal events
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('show.bs.modal', function() {
            console.log('📱 Modal opening:', this.id);
        });
        
        modal.addEventListener('hidden.bs.modal', function() {
            console.log('📱 Modal closed:', this.id);
        });
    });
};

/**
 * Initialize Notifications
 */
SEM.initNotifications = function() {
    // Check for new notifications every 30 seconds
    setInterval(function() {
        SEM.checkNotifications();
    }, 30000);
    
    // Initial check
    SEM.checkNotifications();
};

/**
 * Check for new notifications
 */
SEM.checkNotifications = function() {
    SEM.api('/dashboard/notifications/', 'GET')
        .then(response => {
            if (response.notifications && response.notifications.length > 0) {
                SEM.updateNotificationBadge(response.count);
                
                // Show budget alerts as toasts
                response.notifications.forEach(notification => {
                    if (notification.type === 'budget_alert') {
                        SEM.showBudgetAlert(notification);
                    }
                });
            }
        })
        .catch(error => {
            console.error('Error fetching notifications:', error);
        });
};

/**
 * Show budget alert as toast
 */
SEM.showBudgetAlert = function(notification) {
    const toastContainer = document.getElementById('toast-container');
    if (!toastContainer) return;
    
    const toastId = 'toast-' + notification.id;
    
    // Check if toast already exists
    if (document.getElementById(toastId)) return;
    
    const toastHtml = `
        <div class="toast" id="${toastId}" role="alert" aria-live="assertive" aria-atomic="true" data-bs-delay="8000">
            <div class="toast-header">
                <i class="fas fa-exclamation-triangle text-warning me-2"></i>
                <strong class="me-auto">${notification.title}</strong>
                <small class="text-muted">just now</small>
                <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
            <div class="toast-body">
                ${notification.message}
                <div class="mt-2 pt-2 border-top">
                    <a href="/dashboard/budgets/" class="btn btn-primary btn-sm">View Budgets</a>
                </div>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    // Remove toast element after it's hidden
    toastElement.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
};

/**
 * Initialize Floating Action Button
 */
SEM.initFAB = function() {
    const fabBtn = document.querySelector('.fab-btn');
    
    if (fabBtn) {
        // Add click animation
        fabBtn.addEventListener('click', function() {
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = '';
            }, 150);
        });
    }
};

/**
 * Setup global event listeners
 */
SEM.setupGlobalEvents = function() {
    // Handle AJAX form submissions
    document.addEventListener('submit', function(e) {
        if (e.target.classList.contains('ajax-form')) {
            e.preventDefault();
            SEM.handleAjaxForm(e.target);
        }
    });
    
    // Handle AJAX links
    document.addEventListener('click', function(e) {
        if (e.target.closest('.ajax-link')) {
            e.preventDefault();
            SEM.handleAjaxLink(e.target.closest('.ajax-link'));
        }
    });
    
    // Handle keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        SEM.handleKeyboardShortcuts(e);
    });
};

/**
 * Handle AJAX form submissions
 */
SEM.handleAjaxForm = function(form) {
    const formData = new FormData(form);
    const method = form.method || 'POST';
    const url = form.action;
    
    // Add loading state
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn?.textContent;
    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    }
    
    SEM.api.request(method, url, formData)
        .then(response => {
            if (response.success) {
                SEM.showToast(response.message || 'Operation completed successfully', 'success');
                
                // Handle redirect
                if (response.redirect) {
                    window.location.href = response.redirect;
                } else {
                    // Reload page or update content
                    window.location.reload();
                }
            } else {
                SEM.showToast(response.message || 'Operation failed', 'error');
                SEM.displayFormErrors(form, response.errors);
            }
        })
        .catch(error => {
            console.error('Form submission error:', error);
            SEM.showToast('An error occurred. Please try again.', 'error');
        })
        .finally(() => {
            // Remove loading state
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.textContent = originalText;
            }
        });
};

/**
 * Display form errors
 */
SEM.displayFormErrors = function(form, errors) {
    // Clear existing errors
    form.querySelectorAll('.is-invalid').forEach(el => el.classList.remove('is-invalid'));
    form.querySelectorAll('.invalid-feedback').forEach(el => el.remove());
    
    // Display new errors
    if (errors) {
        Object.keys(errors).forEach(field => {
            const input = form.querySelector(`[name="${field}"]`);
            if (input) {
                input.classList.add('is-invalid');
                const feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                feedback.textContent = errors[field][0];
                input.parentNode.appendChild(feedback);
            }
        });
    }
};

/**
 * Handle keyboard shortcuts
 */
SEM.handleKeyboardShortcuts = function(e) {
    // Ctrl/Cmd + K for search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.getElementById('global-search') || document.getElementById('mobile-search-input');
        if (searchInput) {
            searchInput.focus();
        }
    }
    
    // Escape to close sidebar/modals
    if (e.key === 'Escape') {
        SEM.closeSidebar();
    }
};

/**
 * Initialize page-specific functionality
 */
SEM.initPageSpecific = function() {
    const body = document.body;
    const pageClasses = body.className.split(' ');
    
    pageClasses.forEach(className => {
        switch (className) {
            case 'dashboard-page':
                SEM.initDashboard?.();
                break;
            case 'expenses-page':
                SEM.initExpenses?.();
                break;
            case 'splitting-page':
                SEM.initSplitting?.();
                break;
            case 'analytics-page':
                SEM.initAnalytics?.();
                break;
        }
    });
};

/**
 * Show toast notification
 */
SEM.showToast = function(message, type = 'info', duration = null) {
    const toastContainer = document.getElementById('toast-container');
    if (!toastContainer) return;
    
    const toastId = 'toast-' + Date.now();
    const toastHtml = `
        <div class="toast" id="${toastId}" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="toast-header">
                <i class="fas ${SEM.getToastIcon(type)} text-${type} me-2"></i>
                <strong class="me-auto">${SEM.getToastTitle(type)}</strong>
                <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, {
        delay: duration || SEM.config.toastDuration
    });
    
    toast.show();
    
    // Remove toast element after it's hidden
    toastElement.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
};

/**
 * Get toast icon based on type
 */
SEM.getToastIcon = function(type) {
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-triangle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    return icons[type] || icons.info;
};

/**
 * Get toast title based on type
 */
SEM.getToastTitle = function(type) {
    const titles = {
        success: 'Success',
        error: 'Error',
        warning: 'Warning',
        info: 'Information'
    };
    return titles[type] || titles.info;
};

/**
 * API Helper Methods
 */
SEM.api.get = function(url, params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const fullUrl = queryString ? `${url}?${queryString}` : url;
    return SEM.api.request('GET', fullUrl);
};

SEM.api.post = function(url, data = {}) {
    return SEM.api.request('POST', url, data);
};

SEM.api.put = function(url, data = {}) {
    return SEM.api.request('PUT', url, data);
};

SEM.api.delete = function(url) {
    return SEM.api.request('DELETE', url);
};

SEM.api.request = function(method, url, data = null) {
    const options = {
        method: method,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
        }
    };
    
    // Add CSRF token for non-GET requests
    if (method !== 'GET' && SEM.config.csrfToken) {
        options.headers['X-CSRFToken'] = SEM.config.csrfToken;
    }
    
    // Handle data
    if (data) {
        if (data instanceof FormData) {
            options.body = data;
        } else {
            options.headers['Content-Type'] = 'application/json';
            options.body = JSON.stringify(data);
        }
    }
    
    return fetch(url, options)
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return response.json();
        });
};

/**
 * Utility Functions
 */
SEM.utils.formatCurrency = function(amount, currency = '₹') {
    if (typeof amount !== 'number') {
        amount = parseFloat(amount) || 0;
    }
    
    if (amount >= 10000000) { // 1 crore
        return `${currency}${(amount / 10000000).toFixed(2)} Cr`;
    } else if (amount >= 100000) { // 1 lakh
        return `${currency}${(amount / 100000).toFixed(2)} L`;
    } else {
        return `${currency}${amount.toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
    }
};

SEM.utils.formatDate = function(date, format = 'DD/MM/YYYY') {
    if (typeof date === 'string') {
        date = new Date(date);
    }
    
    if (!(date instanceof Date) || isNaN(date)) {
        return '';
    }
    
    const day = String(date.getDate()).padStart(2, '0');
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const year = date.getFullYear();
    
    return format
        .replace('DD', day)
        .replace('MM', month)
        .replace('YYYY', year);
};

SEM.utils.debounce = function(func, delay) {
    let timeoutId;
    return function(...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func.apply(this, args), delay);
    };
};

SEM.utils.throttle = function(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
};

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SEM;
}