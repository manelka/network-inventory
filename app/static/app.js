// Network Device Inventory - Main JavaScript Application

class NetworkInventory {
    constructor() {
        this.apiBase = '/api';
        this.currentPage = 'dashboard';
        this.devices = [];
        this.stats = {};
        this.auditLogs = [];
        this.init();
    }

    async init() {
        this.setupEventListeners();
        this.setCurrentPage();
        await this.loadInitialData();
    }

    setupEventListeners() {
        // Navigation
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('nav-link')) {
                e.preventDefault();
                const page = e.target.getAttribute('href').substring(1);
                this.navigateTo(page);
            }
        });

        // Form submissions
        document.addEventListener('submit', (e) => {
            if (e.target.id === 'deviceForm') {
                e.preventDefault();
                this.handleDeviceForm(e.target);
            }
        });

        // Search functionality
        const searchInput = document.getElementById('searchInput');
        if (searchInput) {
            searchInput.addEventListener('input', debounce((e) => {
                this.searchDevices(e.target.value);
            }, 300));
        }

        // Refresh buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('refresh-btn')) {
                e.preventDefault();
                this.refreshData();
            }
        });
    }

    setCurrentPage() {
        const path = window.location.pathname;
        if (path === '/devices') {
            this.currentPage = 'devices';
        } else if (path === '/audit') {
            this.currentPage = 'audit';
        } else {
            this.currentPage = 'dashboard';
        }
        this.updateActiveNavigation();
    }

    updateActiveNavigation() {
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        
        const activeLink = document.querySelector(`[href="/${this.currentPage}"]`);
        if (activeLink) {
            activeLink.classList.add('active');
        }
    }

    navigateTo(page) {
        window.location.href = `/${page}`;
    }

    async loadInitialData() {
        try {
            if (this.currentPage === 'dashboard') {
                await Promise.all([
                    this.loadStats(),
                    this.loadRecentDevices(),
                    this.loadRecentAuditLogs()
                ]);
            } else if (this.currentPage === 'devices') {
                await this.loadDevices();
            } else if (this.currentPage === 'audit') {
                await this.loadAuditLogs();
            }
        } catch (error) {
            this.showError('Failed to load data: ' + error.message);
        }
    }

    async refreshData() {
        this.showLoading();
        await this.loadInitialData();
        this.hideLoading();
        this.showSuccess('Data refreshed successfully');
    }

    // API Methods
    async apiCall(endpoint, options = {}) {
        const response = await fetch(`${this.apiBase}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'API request failed');
        }

        return response.json();
    }

    // Device Management
    async loadDevices() {
        try {
            this.devices = await this.apiCall('/devices/');
            this.renderDevicesTable();
        } catch (error) {
            this.showError('Failed to load devices: ' + error.message);
        }
    }

    async searchDevices(query) {
        if (!query.trim()) {
            await this.loadDevices();
            return;
        }

        try {
            this.devices = await this.apiCall(`/devices/search?q=${encodeURIComponent(query)}`);
            this.renderDevicesTable();
        } catch (error) {
            this.showError('Search failed: ' + error.message);
        }
    }

    async createDevice(deviceData) {
        try {
            const device = await this.apiCall('/devices/', {
                method: 'POST',
                body: JSON.stringify(deviceData)
            });
            this.showSuccess('Device created successfully');
            await this.loadDevices();
            this.closeModal();
            return device;
        } catch (error) {
            this.showError('Failed to create device: ' + error.message);
            throw error;
        }
    }

    async updateDevice(deviceId, deviceData) {
        try {
            const device = await this.apiCall(`/devices/${deviceId}`, {
                method: 'PUT',
                body: JSON.stringify(deviceData)
            });
            this.showSuccess('Device updated successfully');
            await this.loadDevices();
            this.closeModal();
            return device;
        } catch (error) {
            this.showError('Failed to update device: ' + error.message);
            throw error;
        }
    }

    async deleteDevice(deviceId) {
        if (!confirm('Are you sure you want to delete this device?')) {
            return;
        }

        try {
            await this.apiCall(`/devices/${deviceId}`, {
                method: 'DELETE'
            });
            this.showSuccess('Device deleted successfully');
            await this.loadDevices();
        } catch (error) {
            this.showError('Failed to delete device: ' + error.message);
        }
    }

    async pingDevice(deviceId) {
        try {
            const result = await this.apiCall(`/devices/${deviceId}/ping`, {
                method: 'POST'
            });
            
            if (result.is_reachable) {
                this.showSuccess(`Device is reachable (${result.response_time})`);
            } else {
                this.showWarning('Device is not reachable');
            }
            
            await this.loadDevices();
            return result;
        } catch (error) {
            this.showError('Ping failed: ' + error.message);
        }
    }

    async pingAllDevices() {
        try {
            this.showLoading('Pinging all devices...');
            const result = await this.apiCall('/devices/ping-all', {
                method: 'POST'
            });
            
            this.showSuccess(`Ping completed: ${result.reachable} reachable, ${result.unreachable} unreachable`);
            await this.loadDevices();
            return result;
        } catch (error) {
            this.showError('Bulk ping failed: ' + error.message);
        } finally {
            this.hideLoading();
        }
    }

    // Statistics
    async loadStats() {
        try {
            this.stats = await this.apiCall('/devices/stats');
            this.renderStats();
        } catch (error) {
            this.showError('Failed to load statistics: ' + error.message);
        }
    }

    async loadRecentDevices() {
        try {
            const devices = await this.apiCall('/devices/?limit=5');
            this.renderRecentDevices(devices);
        } catch (error) {
            console.error('Failed to load recent devices:', error);
        }
    }

    // Audit Logs
    async loadAuditLogs(filters = {}) {
        try {
            let endpoint = '/audit/logs?limit=100';
            
            if (filters.action) endpoint += `&action=${encodeURIComponent(filters.action)}`;
            if (filters.username) endpoint += `&username=${encodeURIComponent(filters.username)}`;
            if (filters.hours) endpoint += `&hours=${filters.hours}`;
            if (filters.search) endpoint += `&search=${encodeURIComponent(filters.search)}`;

            this.auditLogs = await this.apiCall(endpoint);
            this.renderAuditLogs();
        } catch (error) {
            this.showError('Failed to load audit logs: ' + error.message);
        }
    }

    async loadRecentAuditLogs() {
        try {
            const logs = await this.apiCall('/audit/logs?limit=10&hours=24');
            this.renderRecentAuditLogs(logs);
        } catch (error) {
            console.error('Failed to load recent audit logs:', error);
        }
    }

    // Rendering Methods
    renderStats() {
        const statsContainer = document.getElementById('statsContainer');
        if (!statsContainer) return;

        const { total_devices, reachable_devices, unreachable_devices, reachability_percentage } = this.stats;

        statsContainer.innerHTML = `
            <div class="grid grid-cols-4">
                <div class="card">
                    <div class="stat-card">
                        <span class="stat-number">${total_devices}</span>
                        <div class="stat-label">Total Devices</div>
                    </div>
                </div>
                <div class="card">
                    <div class="stat-card">
                        <span class="stat-number" style="color: var(--success-color);">${reachable_devices}</span>
                        <div class="stat-label">Reachable</div>
                    </div>
                </div>
                <div class="card">
                    <div class="stat-card">
                        <span class="stat-number" style="color: var(--danger-color);">${unreachable_devices}</span>
                        <div class="stat-label">Unreachable</div>
                    </div>
                </div>
                <div class="card">
                    <div class="stat-card">
                        <span class="stat-number">${reachability_percentage}%</span>
                        <div class="stat-label">Reachability</div>
                    </div>
                </div>
            </div>
        `;
    }

    renderDevicesTable() {
        const tableContainer = document.getElementById('devicesTable');
        if (!tableContainer) return;

        const tableHTML = `
            <div class="table-container">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Hostname</th>
                            <th>IP Address</th>
                            <th>Type</th>
                            <th>Status</th>
                            <th>Last Ping</th>
                            <th>Location</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${this.devices.map(device => `
                            <tr>
                                <td><strong>${device.hostname}</strong></td>
                                <td>${device.ip_address}</td>
                                <td>${device.device_type}</td>
                                <td>
                                    <span class="status ${device.is_reachable ? 'status-online' : 'status-offline'}">
                                        <span class="status-dot"></span>
                                        ${device.is_reachable ? 'Online' : 'Offline'}
                                        ${device.ping_response_time ? `(${device.ping_response_time})` : ''}
                                    </span>
                                </td>
                                <td>${device.last_ping_time ? new Date(device.last_ping_time).toLocaleString() : 'Never'}</td>
                                <td>${device.location || '-'}</td>
                                <td>
                                    <button class="btn btn-sm btn-primary" onclick="app.editDevice(${device.id})">Edit</button>
                                    <button class="btn btn-sm btn-outline" onclick="app.pingDevice(${device.id})">Ping</button>
                                    <button class="btn btn-sm btn-danger" onclick="app.deleteDevice(${device.id})">Delete</button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;

        tableContainer.innerHTML = tableHTML;
    }

    renderRecentDevices(devices) {
        const container = document.getElementById('recentDevices');
        if (!container) return;

        container.innerHTML = `
            <div class="table-container">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Hostname</th>
                            <th>IP Address</th>
                            <th>Status</th>
                            <th>Type</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${devices.slice(0, 5).map(device => `
                            <tr>
                                <td>${device.hostname}</td>
                                <td>${device.ip_address}</td>
                                <td>
                                    <span class="status ${device.is_reachable ? 'status-online' : 'status-offline'}">
                                        <span class="status-dot"></span>
                                        ${device.is_reachable ? 'Online' : 'Offline'}
                                    </span>
                                </td>
                                <td>${device.device_type}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }

    renderAuditLogs() {
        const container = document.getElementById('auditLogsTable');
        if (!container) return;

        container.innerHTML = `
            <div class="table-container">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Timestamp</th>
                            <th>Action</th>
                            <th>Resource</th>
                            <th>User</th>
                            <th>Description</th>
                            <th>IP Address</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${this.auditLogs.map(log => `
                            <tr>
                                <td>${new Date(log.timestamp).toLocaleString()}</td>
                                <td><span class="btn btn-sm btn-outline">${log.action}</span></td>
                                <td>${log.resource_name || log.resource_type}</td>
                                <td>${log.username}</td>
                                <td>${log.description || '-'}</td>
                                <td>${log.user_ip || '-'}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }

    renderRecentAuditLogs(logs) {
        const container = document.getElementById('recentAuditLogs');
        if (!container) return;

        container.innerHTML = `
            <div class="table-container">
                <table class="table">
                    <thead>
                        <tr>
                            <th>Time</th>
                            <th>Action</th>
                            <th>User</th>
                            <th>Description</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${logs.slice(0, 10).map(log => `
                            <tr>
                                <td>${new Date(log.timestamp).toLocaleTimeString()}</td>
                                <td>${log.action}</td>
                                <td>${log.username}</td>
                                <td>${log.description || '-'}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }

    // Form Handling
    async handleDeviceForm(form) {
        const formData = new FormData(form);
        const deviceData = Object.fromEntries(formData.entries());
        
        // Convert port to number
        if (deviceData.management_port) {
            deviceData.management_port = parseInt(deviceData.management_port);
        }

        try {
            const deviceId = form.dataset.deviceId;
            if (deviceId) {
                await this.updateDevice(deviceId, deviceData);
            } else {
                await this.createDevice(deviceData);
            }
        } catch (error) {
            // Error already shown in create/update methods
        }
    }

    // Modal Management
    showDeviceModal(device = null) {
        const modal = document.getElementById('deviceModal');
        const form = document.getElementById('deviceForm');
        const title = document.getElementById('modalTitle');

        if (device) {
            title.textContent = 'Edit Device';
            form.dataset.deviceId = device.id;
            
            // Populate form fields
            Object.keys(device).forEach(key => {
                const input = form.querySelector(`[name="${key}"]`);
                if (input) {
                    input.value = device[key] || '';
                }
            });
        } else {
            title.textContent = 'Add New Device';
            form.reset();
            delete form.dataset.deviceId;
        }

        modal.classList.remove('hidden');
    }

    async editDevice(deviceId) {
        try {
            const device = await this.apiCall(`/devices/${deviceId}`);
            this.showDeviceModal(device);
        } catch (error) {
            this.showError('Failed to load device details: ' + error.message);
        }
    }

    closeModal() {
        const modals = document.querySelectorAll('.modal-overlay');
        modals.forEach(modal => modal.classList.add('hidden'));
    }

    // Notification Methods
    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type}`;
        notification.textContent = message;
        
        const container = document.getElementById('notifications') || document.body;
        container.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }

    showSuccess(message) {
        this.showNotification(message, 'success');
    }

    showError(message) {
        this.showNotification(message, 'error');
    }

    showWarning(message) {
        this.showNotification(message, 'warning');
    }

    showLoading(message = 'Loading...') {
        const loading = document.getElementById('loading');
        if (loading) {
            loading.textContent = message;
            loading.classList.remove('hidden');
        }
    }

    hideLoading() {
        const loading = document.getElementById('loading');
        if (loading) {
            loading.classList.add('hidden');
        }
    }
}

// Utility Functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Initialize the application
const app = new NetworkInventory();

// Global event listeners for modal close
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-overlay') || e.target.classList.contains('modal-close')) {
        app.closeModal();
    }
});

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        app.closeModal();
    }
});