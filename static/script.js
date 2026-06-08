// Global Chart Reference
let attentionChart = null;

// Initial Stats
let focusedTime = 0;
let distractingTime = 0;
let isMuted = false;

// Initialize Chart
function initChart() {
    const ctx = document.getElementById('attentionChart').getContext('2d');
    attentionChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Focused', 'Distracted'],
            datasets: [{
                data: [0, 0],
                backgroundColor: [
                    '#10b981', // Emerald
                    '#f43f5e'  // Rose
                ],
                borderWidth: 2,
                borderColor: '#1e293b',
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#94a3b8',
                        font: {
                            family: 'Inter',
                            size: 11
                        },
                        padding: 15
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ` ${context.label}: ${context.raw} seconds`;
                        }
                    }
                }
            },
            cutout: '70%'
        }
    });
}

// Update Chart Data
function updateChart(focused, distracting) {
    if (!attentionChart) return;
    
    // Fallback display if everything is 0
    if (focused === 0 && distracting === 0) {
        attentionChart.data.datasets[0].data = [1, 0];
        attentionChart.data.datasets[0].backgroundColor = ['rgba(255,255,255,0.05)', '#f43f5e'];
    } else {
        attentionChart.data.datasets[0].data = [focused, distracting];
        attentionChart.data.datasets[0].backgroundColor = ['#10b981', '#f43f5e'];
    }
    attentionChart.update();
}

// Convert seconds to HH:MM:SS format
function formatTime(seconds) {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    const pad = (num) => String(num).padStart(2, '0');
    return `${pad(hrs)}:${pad(mins)}:${pad(secs)}`;
}

// Fetch session updates
function updateDashboard() {
    fetch("/monitor")
        .then(res => res.json())
        .then(data => {
            focusedTime = data.focused;
            distractingTime = data.distracting;
            
            // 1. Time elements
            const remaining = Math.max(0, data.duration - data.focused);
            document.getElementById("timer-time").innerText = formatTime(remaining);
            
            // 2. Stats summary values
            document.getElementById("stat-focused").innerText = data.focused + "s";
            document.getElementById("stat-distracted").innerText = data.distracting + "s";
            
            // 3. Progress bar update
            const progress = data.duration > 0 ? Math.min(100, Math.round((data.focused / data.duration) * 100)) : 0;
            document.getElementById("progress-percentage").innerText = progress + "%";
            document.getElementById("progress-fill").style.width = progress + "%";
            
            // 4. Update status badges/styles
            const statusCard = document.getElementById("status-card");
            const statusText = document.getElementById("status-text");
            
            if (data.status === "Focused") {
                statusCard.className = "status-card productive-state";
                statusText.innerText = "Status: Productive Activity Detected";
            } else if (data.status === "Distracting") {
                statusCard.className = "status-card distracting-state";
                statusText.innerText = "Status: Intent Drift Detected!";
            } else if (data.status === "Viewing Dashboard") {
                statusCard.className = "status-card";
                statusText.innerText = "Status: Viewing Focus Dashboard";
            } else if (data.status === "Unrelated Activity") {
                statusCard.className = "status-card unrelated-state";
                statusText.innerText = "Status: Off-Task (Not your goal)";
            } else if (data.status === "Session Completed") {
                statusCard.className = "status-card";
                statusText.innerText = "Status: Focus Session Successfully Completed!";
                alert("🎉 Focus session successfully completed!");
                stopSessionRedirect();
            } else {
                statusCard.className = "status-card";
                statusText.innerText = "Status: " + data.status;
            }
            
            // 5. Update chart
            updateChart(data.focused, data.distracting);
        })
        .catch(err => console.error("Monitor polling error:", err));
}

// Redirect and stop session
function stopSessionRedirect() {
    fetch("/api/stop_session", { method: "POST" })
        .then(() => {
            window.location.href = "/";
        });
}

// Toggle mute notifications
function setupMuteControl() {
    const muteBtn = document.getElementById("mute-btn");
    
    // Check initial status
    fetch("/api/get_mute")
        .then(res => res.json())
        .then(data => {
            isMuted = data.muted;
            updateMuteButtonUI();
        });

    muteBtn.addEventListener("click", () => {
        isMuted = !isMuted;
        fetch("/api/toggle_mute", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ mute: isMuted })
        })
        .then(res => res.json())
        .then(data => {
            isMuted = data.muted;
            updateMuteButtonUI();
        });
    });
}

// Update Mute UI
function updateMuteButtonUI() {
    const muteIcon = document.getElementById("mute-icon");
    const muteText = document.getElementById("mute-text");
    const muteBtn = document.getElementById("mute-btn");
    
    if (isMuted) {
        muteIcon.innerText = "🔕";
        muteText.innerText = "SMS Alerts Muted";
        muteBtn.classList.remove("btn-secondary");
        muteBtn.classList.add("btn-danger");
        muteBtn.style.opacity = "0.8";
    } else {
        muteIcon.innerText = "🔔";
        muteText.innerText = "SMS Alerts Active";
        muteBtn.classList.remove("btn-danger");
        muteBtn.classList.add("btn-secondary");
        muteBtn.style.opacity = "1";
    }
}

// Fetch and render timeline log
function updateTimeline() {
    fetch("/api/history")
        .then(res => res.json())
        .then(data => {
            const timeline = document.getElementById("timeline-log");
            if (data.length === 0) {
                timeline.innerHTML = '<div class="timeline-empty">Monitoring active applications...</div>';
                return;
            }
            
            let html = "";
            data.forEach(item => {
                let catClass = "unkn";
                let typeText = "Unknown";
                
                if (item.category === "productive") {
                    catClass = "prod";
                    typeText = "Productive";
                } else if (item.category === "distracting") {
                    catClass = "dist";
                    typeText = "Distracting";
                }
                
                // Extract just the time from ctime (format: "Mon Jun  8 12:36:51 2026")
                const timeStr = item.timestamp.split(" ")[3] || item.timestamp;
                
                html += `
                    <div class="timeline-item ${catClass}">
                        <div class="timeline-left">
                            <span class="timeline-dot"></span>
                            <div>
                                <span class="timeline-activity" title="${item.activity}">${item.activity}</span>
                                <span class="timeline-cat-name">${typeText}</span>
                            </div>
                        </div>
                        <span class="timeline-time">${timeStr}</span>
                    </div>
                `;
            });
            
            timeline.innerHTML = html;
        })
        .catch(err => console.error("Timeline loading error:", err));
}

// Load Categories mapping
function loadCategories() {
    fetch("/api/categories")
        .then(res => res.json())
        .then(categories => {
            renderCategoriesTable(categories);
        })
        .catch(err => console.error("Categories loading error:", err));
}

// Render Categories inside table
function renderCategoriesTable(categories) {
    const tableBody = document.getElementById("categories-table-body");
    
    if (categories.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="3" class="loading-text">No application rules defined yet.</td></tr>';
        return;
    }
    
    let html = "";
    categories.forEach(item => {
        const catBadge = item.category === "productive" 
            ? '<span class="cat-badge productive">Productive</span>' 
            : '<span class="cat-badge distracting">Distracting</span>';
            
        html += `
            <tr class="category-row" data-app="${item.app_name}">
                <td title="${item.app_name}"><strong>${item.app_name}</strong></td>
                <td>${catBadge}</td>
                <td>
                    <button class="btn-delete" onclick="deleteCategory('${item.app_name}')" title="Delete keyword">
                        🗑️
                    </button>
                </td>
            </tr>
        `;
    });
    
    tableBody.innerHTML = html;
    filterCategories(); // Reapply search filters if active
}

// Delete category item
function deleteCategory(appName) {
    if (!confirm(`Are you sure you want to delete the classification rules for "${appName}"?`)) {
        return;
    }
    
    fetch("/api/categories", {
        method: "DELETE",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ app_name: appName })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            loadCategories();
        } else {
            alert("Delete failed: " + data.message);
        }
    })
    .catch(err => console.error("Error deleting category:", err));
}

// Add category item
function setupCategoryForm() {
    const form = document.getElementById("add-category-form");
    form.addEventListener("submit", (e) => {
        e.preventDefault();
        
        const appNameInput = document.getElementById("cat-app-name");
        const categoryInput = document.getElementById("cat-category");
        
        const payload = {
            app_name: appNameInput.value,
            category: categoryInput.value
        };
        
        fetch("/api/categories", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                appNameInput.value = "";
                loadCategories();
            } else {
                alert("Add failed: " + data.message);
            }
        })
        .catch(err => console.error("Error adding category:", err));
    });
}

// Search Filter Categories list
function filterCategories() {
    const searchInput = document.getElementById("cat-search");
    if (!searchInput) return;
    
    searchInput.addEventListener("input", () => {
        const query = searchInput.value.toLowerCase();
        const rows = document.querySelectorAll(".category-row");
        
        rows.forEach(row => {
            const appName = row.getAttribute("data-app") || "";
            if (appName.includes(query)) {
                row.style.display = "";
            } else {
                row.style.display = "none";
            }
        });
    });
}

// Main Load Function
window.onload = function() {
    // 1. Setup Chart
    if (document.getElementById("attentionChart")) {
        initChart();
    }
    
    // 2. Initial Data Pulls & Set Intervals
    if (document.getElementById("timer-time")) {
        updateDashboard();
        updateTimeline();
        loadCategories();
        
        // Setup control event listeners
        setupMuteControl();
        document.getElementById("stop-btn").addEventListener("click", stopSessionRedirect);
        
        // Dynamic settings panels setups
        setupCategoryForm();
        filterCategories();
        
        // Set loops
        setInterval(updateDashboard, 1000);
        setInterval(updateTimeline, 3000);
    }
};