// Support System JavaScript Functions

// Global variables
let notificationSocket = null;
let currentUser = null;
let refreshInterval = null;

// Initialize support system
document.addEventListener('DOMContentLoaded', function() {
    initializeSupport();
    setupNotifications();
    setupRealTimeUpdates();
});

// Initialize support system
function initializeSupport() {
    // Get current user info
    const userElement = document.querySelector('[data-user-id]');
    if (userElement) {
        currentUser = {
            id: userElement.dataset.userId,
            name: userElement.dataset.userName,
            role: userElement.dataset.userRole
        };
    }
    
    // Setup tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Setup auto-refresh for certain pages
    if (window.location.pathname.includes('/support/')) {
        setupAutoRefresh();
    }
}

// Setup notifications
function setupNotifications() {
    // Load initial notifications
    loadNotifications();
    
    // Setup notification polling
    setInterval(loadNotifications, 30000); // Every 30 seconds
    
    // Mark all as read handler
    const markAllReadBtn = document.getElementById('markAllRead');
    if (markAllReadBtn) {
        markAllReadBtn.addEventListener('click', markAllNotificationsRead);
    }
}

// Load notifications
function loadNotifications() {
    fetch('/api/notifications')
        .then(response => response.json())
        .then(data => {
            updateNotificationUI(data.notifications);
            updateNotificationBadge(data.unread_count);
        })
        .catch(error => {
            console.error('Error loading notifications:', error);
        });
}

// Update notification UI
function updateNotificationUI(notifications) {
    const notificationsList = document.getElementById('notificationsList');
    if (!notificationsList) return;
    
    if (notifications.length === 0) {
        notificationsList.innerHTML = `
            <div class="text-center p-3 text-muted">
                <i class="fas fa-bell-slash"></i>
                <p class="mb-0 mt-2">لا توجد إشعارات</p>
            </div>
        `;
        return;
    }
    
    notificationsList.innerHTML = notifications.map(notification => `
        <div class="notification-item ${notification.is_read ? '' : 'unread'}" data-id="${notification.id}">
            <div class="d-flex align-items-start">
                <div class="notification-icon bg-${getNotificationColor(notification.type)}">
                    <i class="fas fa-${getNotificationIcon(notification.type)} text-white"></i>
                </div>
                <div class="flex-grow-1">
                    <h6 class="mb-1">${notification.title}</h6>
                    <p class="mb-1 text-muted small">${notification.message}</p>
                    <small class="text-muted">${formatTimeAgo(notification.created_at)}</small>
                </div>
                ${!notification.is_read ? '<div class="notification-dot bg-primary"></div>' : ''}
            </div>
        </div>
    `).join('');
    
    // Add click handlers
    notificationsList.querySelectorAll('.notification-item').forEach(item => {
        item.addEventListener('click', function() {
            markNotificationRead(this.dataset.id);
            // Navigate to related page if applicable
            const notification = notifications.find(n => n.id == this.dataset.id);
            if (notification.action_url) {
                window.location.href = notification.action_url;
            }
        });
    });
}

// Update notification badge
function updateNotificationBadge(count) {
    const badge = document.getElementById('notificationBadge');
    if (!badge) return;
    
    if (count > 0) {
        badge.textContent = count > 99 ? '99+' : count;
        badge.style.display = 'block';
    } else {
        badge.style.display = 'none';
    }
}

// Get notification color based on type
function getNotificationColor(type) {
    const colors = {
        'ticket_created': 'primary',
        'ticket_updated': 'info',
        'ticket_assigned': 'success',
        'maintenance_due': 'warning',
        'security_alert': 'danger',
        'system_down': 'danger',
        'backup_completed': 'success'
    };
    return colors[type] || 'secondary';
}

// Get notification icon based on type
function getNotificationIcon(type) {
    const icons = {
        'ticket_created': 'ticket-alt',
        'ticket_updated': 'edit',
        'ticket_assigned': 'user-check',
        'maintenance_due': 'tools',
        'security_alert': 'shield-alt',
        'system_down': 'exclamation-triangle',
        'backup_completed': 'check-circle'
    };
    return icons[type] || 'bell';
}

// Format time ago
function formatTimeAgo(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffInSeconds = Math.floor((now - date) / 1000);
    
    if (diffInSeconds < 60) return 'الآن';
    if (diffInSeconds < 3600) return `${Math.floor(diffInSeconds / 60)} دقيقة`;
    if (diffInSeconds < 86400) return `${Math.floor(diffInSeconds / 3600)} ساعة`;
    return `${Math.floor(diffInSeconds / 86400)} يوم`;
}

// Mark notification as read
function markNotificationRead(notificationId) {
    fetch(`/api/notifications/${notificationId}/read`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            loadNotifications(); // Refresh notifications
        }
    })
    .catch(error => {
        console.error('Error marking notification as read:', error);
    });
}

// Mark all notifications as read
function markAllNotificationsRead() {
    fetch('/api/notifications/mark-all-read', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            loadNotifications(); // Refresh notifications
        }
    })
    .catch(error => {
        console.error('Error marking all notifications as read:', error);
    });
}

// Setup real-time updates
function setupRealTimeUpdates() {
    // Check if WebSocket is supported
    if (typeof WebSocket !== 'undefined') {
        connectWebSocket();
    } else {
        // Fallback to polling
        setupPolling();
    }
}

// Connect WebSocket for real-time updates
function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/support`;
    
    try {
        notificationSocket = new WebSocket(wsUrl);
        
        notificationSocket.onopen = function(event) {
            console.log('WebSocket connected');
        };
        
        notificationSocket.onmessage = function(event) {
            const data = JSON.parse(event.data);
            handleRealTimeUpdate(data);
        };
        
        notificationSocket.onclose = function(event) {
            console.log('WebSocket disconnected');
            // Attempt to reconnect after 5 seconds
            setTimeout(connectWebSocket, 5000);
        };
        
        notificationSocket.onerror = function(error) {
            console.error('WebSocket error:', error);
        };
    } catch (error) {
        console.error('WebSocket connection failed:', error);
        setupPolling(); // Fallback to polling
    }
}

// Handle real-time updates
function handleRealTimeUpdate(data) {
    switch (data.type) {
        case 'notification':
            loadNotifications();
            showToast(data.title, data.message, 'info');
            break;
        case 'ticket_update':
            if (window.location.pathname.includes('/support/tickets/')) {
                location.reload();
            }
            break;
        case 'system_alert':
            showToast('تنبيه النظام', data.message, 'warning');
            break;
        case 'security_alert':
            showToast('تنبيه أمني', data.message, 'danger');
            break;
    }
}

// Setup polling as fallback
function setupPolling() {
    refreshInterval = setInterval(function() {
        if (window.location.pathname.includes('/support/')) {
            loadNotifications();
        }
    }, 60000); // Every minute
}

// Setup auto-refresh for certain pages
function setupAutoRefresh() {
    const refreshButton = document.querySelector('[onclick*="refresh"]');
    if (refreshButton) {
        // Auto-refresh every 2 minutes for monitoring pages
        if (window.location.pathname.includes('/monitoring')) {
            setInterval(function() {
                location.reload();
            }, 120000);
        }
    }
}

// Show toast notification
function showToast(title, message, type = 'info') {
    // Create toast element
    const toastId = 'toast-' + Date.now();
    const toastHtml = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert" id="${toastId}">
            <div class="d-flex">
                <div class="toast-body">
                    <strong>${title}</strong><br>
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    // Add to toast container
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '9999';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    // Show toast
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, {
        autohide: true,
        delay: 5000
    });
    toast.show();
    
    // Remove from DOM after hiding
    toastElement.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
}

// Ticket management functions
function updateTicketStatus(ticketId, status) {
    const formData = new FormData();
    formData.append('status', status);
    
    fetch(`/support/tickets/${ticketId}/update-status`, {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('تم التحديث', 'تم تحديث حالة التذكرة بنجاح', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showToast('خطأ', 'حدث خطأ في تحديث التذكرة', 'danger');
        }
    })
    .catch(error => {
        console.error('Error updating ticket status:', error);
        showToast('خطأ', 'حدث خطأ في الاتصال', 'danger');
    });
}

// Remote assistance functions
function startRemoteSession(ticketId, clientId) {
    const formData = new FormData();
    formData.append('ticket_id', ticketId);
    formData.append('client_id', clientId);
    formData.append('session_type', 'screen_share');
    
    fetch('/support/remote/create', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('جلسة جديدة', `تم إنشاء الجلسة: ${data.connection_code}`, 'success');
            // Open remote session window
            window.open(`/support/remote/session/${data.session_id}`, '_blank');
        } else {
            showToast('خطأ', 'حدث خطأ في إنشاء الجلسة', 'danger');
        }
    })
    .catch(error => {
        console.error('Error starting remote session:', error);
        showToast('خطأ', 'حدث خطأ في الاتصال', 'danger');
    });
}

// System monitoring functions
function executeRemoteCommand(assetId, command) {
    if (!confirm(`هل تريد تنفيذ الأمر "${command}" على النظام؟`)) {
        return;
    }
    
    const formData = new FormData();
    formData.append('asset_id', assetId);
    formData.append('command', command);
    
    fetch('/support/remote-command', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('تم الإرسال', 'تم إرسال الأمر بنجاح', 'success');
        } else {
            showToast('خطأ', 'حدث خطأ في إرسال الأمر', 'danger');
        }
    })
    .catch(error => {
        console.error('Error executing remote command:', error);
        showToast('خطأ', 'حدث خطأ في الاتصال', 'danger');
    });
}

// Knowledge base functions
function voteOnArticle(articleId, vote) {
    fetch(`/support/knowledge/${articleId}/vote`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({vote: vote})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('شكراً', 'تم تسجيل تقييمك', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showToast('خطأ', 'حدث خطأ في التقييم', 'danger');
        }
    })
    .catch(error => {
        console.error('Error voting on article:', error);
        showToast('خطأ', 'حدث خطأ في الاتصال', 'danger');
    });
}

// Search functions
function performSearch(query, category = '') {
    const searchParams = new URLSearchParams();
    searchParams.append('search', query);
    if (category) searchParams.append('category', category);
    
    window.location.href = `${window.location.pathname}?${searchParams.toString()}`;
}

// Export functions
function exportData(type, format = 'excel') {
    const url = `/support/export/${type}?format=${format}`;
    window.open(url, '_blank');
}

// Print functions
function printPage() {
    window.print();
}

// Utility functions
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('تم النسخ', 'تم نسخ النص إلى الحافظة', 'success');
    }, function(err) {
        console.error('Could not copy text: ', err);
        showToast('خطأ', 'حدث خطأ في النسخ', 'danger');
    });
}

function formatBytes(bytes, decimals = 2) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}

function formatDuration(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
        return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    } else {
        return `${minutes}:${secs.toString().padStart(2, '0')}`;
    }
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (notificationSocket) {
        notificationSocket.close();
    }
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
});

// Global error handler
window.addEventListener('error', function(event) {
    console.error('Global error:', event.error);
    // Don't show toast for every error, only critical ones
});

// Export functions for global use
window.SupportSystem = {
    updateTicketStatus,
    startRemoteSession,
    executeRemoteCommand,
    voteOnArticle,
    performSearch,
    exportData,
    printPage,
    copyToClipboard,
    showToast
};