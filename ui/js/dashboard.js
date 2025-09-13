// Update statistics with smooth animations! 🎬
function updateStats() {
    fetch('/dashboard/stats')
        .then(response => response.json())
        .then(data => {
            // Only animate if values changed
            if (data.totalRequests !== previousStats.totalRequests) {
                animateValue('total-requests', previousStats.totalRequests, data.totalRequests || 0, 1000);
            }
            if (data.successfulRequests !== previousStats.successfulRequests) {
                animateValue('successful-requests', previousStats.successfulRequests, data.successfulRequests || 0, 1000);
            }
            if (data.failedRequests !== previousStats.failedRequests) {
                animateValue('failed-requests', previousStats.failedRequests, data.failedRequests || 0, 1000);
            }
            
            // Animate response time with decimal precision (rounded to avoid precision issues)
            const avgResponseTime = parseFloat(((data.averageResponseTime || 0) / 1000).toFixed(2));
            if (avgResponseTime !== previousStats.averageResponseTime) {
                animateValue('avg-response-time', previousStats.averageResponseTime, avgResponseTime, 1000, true);
            }

            // Update previous values
            previousStats.totalRequests = data.totalRequests || 0;
            previousStats.successfulRequests = data.successfulRequests || 0;
            previousStats.failedRequests = data.failedRequests || 0;
            previousStats.averageResponseTime = avgResponseTime;
        })
        .catch(error => console.error('Error fetching stats:', error));
}

/**
 * Animate a value from start to end with smooth transition
 * @param {string} id - Element ID
 * @param {number} start - Starting value
 * @param {number} end - Ending value
 * @param {number} duration - Animation duration in ms
 * @param {boolean} isDecimal - Whether to show decimal places
 */
function animateValue(id, start, end, duration, isDecimal = false) {
    const element = document.getElementById(id);
    if (!element) return;
    
    const range = end - start;
    const increment = range / (duration / 16); // 60fps
    let current = start;
    
    // Add animation class
    element.classList.add('data-animate');
    
    const timer = setInterval(() => {
        current += increment;
        
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            current = end;
            clearInterval(timer);
            
            // Remove animation class when done
            setTimeout(() => {
                element.classList.remove('data-animate');
            }, 300);
        }
        
        // Format the value
        if (isDecimal) {
            element.textContent = current.toFixed(2) + 's';
        } else {
            element.textContent = Math.floor(current).toLocaleString();
        }
        
        // Add pulse effect on significant changes
        if (Math.abs(current - end) < Math.abs(increment * 2)) {
            element.style.transform = 'scale(1.05)';
            setTimeout(() => {
                element.style.transform = 'scale(1)';
            }, 200);
        }
    }, 16);
}

// Update request list with smooth animations! 🎭
function updateRequests() {
    const tbody = document.getElementById('requests-tbody');
    if (!tbody) return;

    // Keep existing data visible during fetch for smoother UX
    const existingContent = tbody.innerHTML;

    fetch('/dashboard/requests')
        .then(response => response.json())
        .then(data => {
            // Only update if we have new data or if content changed
            let newContent = '';

            if (!data || data.length === 0) {
                newContent = `
                    <tr>
                        <td colspan="6" class="no-data">
                            <div class="no-data-icon">📊</div>
                            <div class="no-data-text">No requests yet</div>
                        </td>
                    </tr>
                `;
            } else {
                // Sort by time in descending order
                data.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));

                // Show last 20 requests
                const requestsToShow = data.slice(0, 20);

                // Get existing rows
                const existingRows = Array.from(tbody.querySelectorAll('tr:not(.no-data):not(.error-state)'));
                const existingIds = existingRows.map(row => row.dataset.requestId).filter(id => id);
                const currentIds = requestsToShow.map(r => r.id);

                // Check if data is identical (no changes needed)
                const dataUnchanged = existingIds.length === currentIds.length &&
                    existingIds.every(id => currentIds.includes(id)) &&
                    currentIds.every(id => existingIds.includes(id));

                if (dataUnchanged) {
                    // Data hasn't changed, no animation needed
                    return;
                }

                // Find new requests (ones not in existing rows)
                const newRequests = requestsToShow.filter(request =>
                    !existingIds.includes(request.id)
                );

                // Remove rows that are no longer in the data
                existingRows.forEach(row => {
                    const rowId = row.dataset.requestId;
                    if (rowId && !currentIds.includes(rowId)) {
                        row.style.transition = 'all 0.2s ease-out';
                        row.style.opacity = '0';
                        row.style.transform = 'translateX(-10px) scale(0.98)';
                        setTimeout(() => {
                            if (row.parentNode) {
                                row.parentNode.removeChild(row);
                            }
                        }, 200);
                    }
                });

                // Add new rows at the top with animation
                if (newRequests.length > 0) {
                    newRequests.forEach((request, index) => {
                        setTimeout(() => {
                            const row = createRequestRow(request);
                            tbody.insertBefore(row, tbody.firstChild);
                        }, index * 30); // Faster staggered animation
                    });

                    // Highlight new requests
                    highlightNewRequests(newRequests.length);
                }
                return; // Don't set newContent since we're handling rows individually
            }

            // Only update if content actually changed
            if (newContent && newContent !== existingContent) {
                tbody.innerHTML = newContent;
            }
            
        })
        .catch(error => {
            console.error('Error fetching requests:', error);
            // Only show error if we don't have valid content
            const hasValidContent = tbody.innerHTML &&
                !tbody.innerHTML.includes('loading-state') &&
                !tbody.innerHTML.includes('error-state') &&
                tbody.querySelectorAll('tr:not(.no-data):not(.error-state)').length > 0;

            if (!hasValidContent) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="6" class="error-state">
                            <div class="error-icon">⚠️</div>
                            <div class="error-text">Error loading requests</div>
                        </td>
                    </tr>
                `;
            }
        });
}

/**
 * Create a single request row element
 * @param {Object} request - Request data
 * @returns {HTMLElement} The created row element
 */
function createRequestRow(request) {
    const row = document.createElement('tr');
    row.dataset.requestId = request.id; // Add ID for tracking
    row.style.opacity = '0';
    row.style.transform = 'translateX(-10px) scale(0.98)'; // More subtle animation

    // Format time
    let timeStr = "Invalid Date";
    if (request.timestamp) {
        try {
            const time = new Date(request.timestamp);
            if (!isNaN(time.getTime())) {
                timeStr = time.toLocaleTimeString();
            }
        } catch (e) {
            console.error("Time formatting error:", e);
        }
    }

    // Determine model name
    let modelName = "GLM-4.5";
    if (request.path && request.path.includes('glm-4.5v')) {
        modelName = "GLM-4.5V";
    } else if (request.model) {
        modelName = request.model;
    }

    // Status style with enhanced visual feedback
    const statusClass = request.status >= 200 && request.status < 300 ? 'status-success' : 'status-error';
    const statusIcon = request.status >= 200 && request.status < 300 ? '✓' : '✗';

    // Truncate User Agent with tooltip
    let userAgent = request.user_agent || "undefined";
    let displayUserAgent = userAgent;
    if (userAgent.length > 30) {
        displayUserAgent = userAgent.substring(0, 30) + "...";
    }

    // Add performance indicator for duration
    const duration = (request.duration / 1000).toFixed(2);
    const durationClass = parseFloat(duration) > 2 ? 'slow-request' : 'fast-request';

    row.innerHTML = `
        <td class="time-cell">
            <span class="time-value">${timeStr}</span>
            <span class="time-indicator"></span>
        </td>
        <td class="model-cell">
            <span class="model-badge">${modelName}</span>
        </td>
        <td class="method-cell">
            <span class="method-badge ${request.method?.toLowerCase() || 'get'}">${request.method || "GET"}</span>
        </td>
        <td class="status-cell">
            <span class="${statusClass}">
                <span class="status-icon">${statusIcon}</span>
                ${request.status || "undefined"}
            </span>
        </td>
        <td class="duration-cell ${durationClass}">
            <span class="duration-value">${duration}s</span>
            <span class="duration-bar" style="width: ${Math.min(parseFloat(duration) * 20, 100)}%"></span>
        </td>
        <td class="user-agent-cell" title="${userAgent}">
            <span class="user-agent-text">${displayUserAgent}</span>
        </td>
    `;

    // Trigger animation immediately
    requestAnimationFrame(() => {
        row.style.transition = 'all 0.15s ease-out'; // Faster, smoother animation
        row.style.opacity = '1';
        row.style.transform = 'translateX(0) scale(1)';

        // Add hover effect after animation
        setTimeout(() => {
            row.addEventListener('mouseenter', function() {
                this.style.backgroundColor = 'var(--bg-tertiary)';
                this.style.transform = 'scale(1.01)';
            });

            row.addEventListener('mouseleave', function() {
                this.style.backgroundColor = '';
                this.style.transform = 'scale(1)';
            });
        }, 150);
    });

    return row;
}

/**
 * Add a single request row with animation
 * @param {Object} request - Request data
 * @param {HTMLElement} tbody - Table body element
 */
function addRequestRow(request, tbody) {
    const row = createRequestRow(request);
    row.dataset.requestId = request.id; // Ensure ID is set
    tbody.appendChild(row);
}

/**
 * Highlight new requests with visual indicator
 * @param {number} count - Number of new requests
 */
function highlightNewRequests(count) {
    const refreshInfo = document.querySelector('.refresh-info');
    if (refreshInfo) {
        const originalHTML = refreshInfo.innerHTML;
        const refreshText = refreshInfo.querySelector('.refresh-text');
        const refreshStatus = refreshInfo.querySelector('.refresh-status');

        if (refreshText && refreshStatus) {
            refreshText.textContent = `${count} new`;
            refreshStatus.style.color = 'var(--success-color)';
            refreshStatus.style.animation = 'pulse 0.5s ease-in-out infinite';

            // Reset after 1 second (faster for 1s refresh)
            setTimeout(() => {
                refreshText.textContent = 'Auto-refresh: 1s';
                refreshStatus.style.color = 'var(--success-color)';
                refreshStatus.style.animation = 'pulse 2s ease-in-out infinite';
            }, 1000);
        }
    }
}

// Store previous stat values to avoid unnecessary animations (persist across page refreshes)
let previousStats = JSON.parse(localStorage.getItem('dashboardPreviousStats')) || {
    totalRequests: 0,
    successfulRequests: 0,
    failedRequests: 0,
    averageResponseTime: 0
};

// Initial load
updateStats();
updateRequests();

// Auto-refresh every 1 second
setInterval(updateStats, 1000);
setInterval(updateRequests, 1000););
setInterval(updateRequests, 1000);