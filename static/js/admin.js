// --- APPLICATION STATE ---
let currentAdminTab = "A";
let metricsData = {};
let pollingTimer = null;
let lastLogCount = 0;

// --- INITIALIZATION ---
document.addEventListener("DOMContentLoaded", () => {
    // 1. Clock Setup
    initClock();
    
    // 2. Start Simulated ESP32 Camera Canvas Loop
    initCameraCanvas();
    
    // 3. Fetch Admin Metrics and Render
    refreshAdminState();
    
    // 4. Polling Sync (every 3 seconds) for live monitoring
    pollingTimer = setInterval(refreshAdminState, 3000);
});

// --- CLOCK CONTROLLER ---
function initClock() {
    const clockEl = document.getElementById("adminClock");
    setInterval(() => {
        const now = new Date();
        clockEl.textContent = now.toLocaleTimeString([], { hour12: false });
    }, 1000);
}

// --- DYNAMIC DATA POLLING ENGINE ---
async function refreshAdminState() {
    try {
        const res = await fetch("/api/admin/metrics");
        const data = await res.json();
        
        if (data.success) {
            metricsData = data;
            
            // 1. Render Top Header Metrics Cards
            renderMetricsCards();
            
            // 2. Render 2D Grid slots
            renderAdminGrid();
            
            // 3. Render syslog terminal logs
            renderSyslogs();
            
            // 4. Render Active Reservations & Parked Cars Table
            renderActiveTable();
        }
    } catch (e) {
        console.error("Operator Dashboard failed to sync with Flask server.", e);
    }
}

// Render metrics card counters
function renderMetricsCards() {
    const m = metricsData.metrics;
    if (!m) return;
    
    document.getElementById("metricRevenue").textContent = `₹${m.revenue}`;
    document.getElementById("metricOccupied").textContent = String(m.occupied).padStart(2, '0');
    document.getElementById("metricReserved").textContent = String(m.reserved).padStart(2, '0');
    document.getElementById("metricAvailable").textContent = String(m.available).padStart(2, '0');
    
    // Percent ratios
    const total = m.total_slots;
    const occPercent = Math.round((m.occupied / total) * 100) || 0;
    document.getElementById("metricOccupiedPercent").textContent = `${occPercent}% full capacity`;
    document.getElementById("metricCapacityRatio").textContent = `${m.available}/${total} spaces free`;
}

// switch tabs (Building A, B, or C overview)
function switchAdminTab(buildingId) {
    currentAdminTab = buildingId;
    
    // Toggle active tab buttons
    document.querySelectorAll(".tab-btn").forEach(btn => btn.classList.remove("active"));
    document.getElementById(`tab-${buildingId}`).classList.add("active");
    
    playBeep("action");
    renderAdminGrid();
}

// Render active building overview grid
async function renderAdminGrid() {
    const grid = document.getElementById("adminOverviewGrid");
    if (!grid) return;
    
    try {
        const res = await fetch(`/api/slots/${currentAdminTab}`);
        const data = await res.json();
        
        if (data.success) {
            grid.innerHTML = "";
            
            data.slots.forEach(slot => {
                const node = document.createElement("div");
                node.className = `admin-spot-node ${slot.status}`;
                node.id = `admin-spot-${slot.id}`;
                
                let icon = "fa-solid fa-car";
                if (slot.size === "S") icon = "fa-solid fa-motorcycle";
                else if (slot.size === "L") icon = "fa-solid fa-truck-pickup";
                
                // Add exit manual override by clicking occupied slots directly in admin!
                let clickAction = "";
                if (slot.status === "occupied") {
                    clickAction = `onclick="releaseVehicle('${currentAdminTab}', '${slot.id}')"`;
                }
                
                node.innerHTML = `
                    <div class="node-top">
                        <span class="node-bay-id">${slot.id}</span>
                        <span class="node-size">${slot.size}</span>
                    </div>
                    <i class="${icon} node-icon"></i>
                    <div class="node-status-label">${slot.status}</div>
                `;
                
                if (clickAction) {
                    node.setAttribute("onclick", clickAction.split('onclick=')[1].replace(/"/g, ''));
                }
                
                grid.appendChild(node);
            });
        }
    } catch (e) {
        console.error("Failed to render 2D overview grid.", e);
    }
}

// Render rolling terminal syslog feed
function renderSyslogs() {
    const logs = metricsData.system_logs || [];
    const term = document.getElementById("syslogTerminal");
    if (!term) return;
    
    // Clear and build logs
    term.innerHTML = "";
    
    logs.forEach(log => {
        const line = document.createElement("div");
        line.className = `syslog-line syslog-${log.type}`;
        line.textContent = `[${log.timestamp}] [${log.type.toUpperCase()}] ${log.message}`;
        term.appendChild(line);
    });
    
    // If new logs have arrived, play terminal cursor chime!
    if (logs.length > lastLogCount) {
        if (lastLogCount > 0) {
            playBeep("action");
        }
        lastLogCount = logs.length;
        term.scrollTop = term.scrollHeight; // auto scroll
    }
    
    // Re-apply active log filter to newly rendered lines
    if (activeLogFilter !== 'all') {
        filterLogs(activeLogFilter);
    }
}

// Render detailed active tables
function renderActiveTable() {
    const list = metricsData.active_vehicles || [];
    const tableBody = document.getElementById("activeVehiclesTableBody");
    const badgeCount = document.getElementById("activeCarsCountBadge");
    
    if (!tableBody) return;
    
    // Update badge counter
    badgeCount.textContent = `${list.length} Vehicles Active`;
    
    if (list.length === 0) {
        tableBody.innerHTML = `
            <tr class="empty-table-row">
                <td colspan="7"><i class="fa-solid fa-circle-nodes"></i> No active vehicles currently in bays.</td>
            </tr>
        `;
        return;
    }
    
    tableBody.innerHTML = "";
    
    list.forEach(car => {
        const row = document.createElement("tr");
        
        const statusBadge = car.status === "occupied" 
            ? `<span class="badge-session badge-session-occupied"><i class="fa-solid fa-shield-check"></i> Checked-In</span>`
            : `<span class="badge-session badge-session-reserved"><i class="fa-solid fa-clock"></i> Reserved</span>`;
            
        row.innerHTML = `
            <td><span class="plate-badge-admin">${car.plate}</span></td>
            <td>${car.building_name.split(' - ')[0]}</td>
            <td><strong style="font-family: var(--font-term); color: var(--admin-neon);">${car.slot_id}</strong></td>
            <td><span class="badge-size-code">${car.slot_size}</span></td>
            <td>${statusBadge}</td>
            <td><span class="table-time">${car.time}</span></td>
            <td>
                <button class="btn-release-operator" onclick="releaseVehicle('${car.building_id}', '${car.slot_id}')">
                    <i class="fa-solid fa-right-from-bracket"></i> Force Release Slot
                </button>
            </td>
        `;
        tableBody.appendChild(row);
    });
}

// --- SECURE CONTROL DIRECT OVERRIDES ---
async function releaseVehicle(buildingId, slotId) {
    if (confirm(`Emergency Override: Force release slot ${slotId} and raise exit barrier?`)) {
        playBeep("alert");
        try {
            const res = await fetch("/api/release-slot", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ building_id: buildingId, slot_id: slotId })
            });
            const data = await res.json();
            if (data.success) {
                playBeep("success");
                refreshAdminState();
            }
        } catch (e) {
            console.error("API error releasing spot", e);
        }
    }
}

async function triggerGateOverride(gate, action) {
    playBeep("alert");
    try {
        const res = await fetch("/api/admin/gate-override", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ gate: gate, action: action })
        });
        const data = await res.json();
        if (data.success) {
            playBeep("success");
            
            // Highlight bounding box camera scanning overlay
            const label = document.getElementById("bboxPlateText");
            const box = document.getElementById("hudBoundingBox");
            
            label.textContent = `MANUAL OVERRIDE: ${gate} GATE OPEN!`;
            label.style.backgroundColor = "var(--admin-purple)";
            box.style.borderColor = "var(--admin-purple)";
            box.style.opacity = "1";
            
            setTimeout(() => {
                box.style.opacity = "0";
            }, 3000);
            
            refreshAdminState();
        }
    } catch (e) {
        console.error(e);
    }
}

async function triggerSystemReset() {
    if (confirm("🚨 WARNING: Are you sure you want to perform a Global Reset? This will vacate ALL parked/reserved vehicles and reset base metrics!")) {
        playBeep("alert");
        try {
            const res = await fetch("/api/admin/reset", { method: "POST" });
            const data = await res.json();
            if (data.success) {
                playBeep("success");
                refreshAdminState();
            }
        } catch (e) {
            console.error(e);
        }
    }
}

// --- SIMULATED GATE VIDEO CAMERA CANVAS DRAWINGS ---
let camTimer = null;
function initCameraCanvas() {
    const canvas = document.getElementById("cameraOverlayCanvas");
    if (!canvas) return;
    
    // set actual dimensions based on parent container
    const rect = canvas.getBoundingClientRect();
    canvas.width = rect.width || 380;
    canvas.height = rect.height || 285;
    
    const ctx = canvas.getContext("2d");
    let frameCount = 0;
    
    // Camera simulation loop
    function draw() {
        frameCount++;
        
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // 1. Draw static grid scanlines
        ctx.fillStyle = "rgba(79, 70, 229, 0.03)";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // 2. Draw moving static grain (snow)
        ctx.fillStyle = "rgba(15, 23, 42, 0.03)";
        for (let i = 0; i < 150; i++) {
            const x = Math.random() * canvas.width;
            const y = Math.random() * canvas.height;
            const w = Math.random() * 2;
            const h = Math.random() * 2;
            ctx.fillRect(x, y, w, h);
        }
        
        // 3. Draw radar coordinates & crosshair HUD
        ctx.strokeStyle = "rgba(79, 70, 229, 0.25)";
        ctx.lineWidth = 1;
        
        // Crosshairs
        const cx = canvas.width / 2;
        const cy = canvas.height / 2;
        ctx.beginPath(); ctx.moveTo(cx - 20, cy); ctx.lineTo(cx + 20, cy); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(cx, cy - 20); ctx.lineTo(cx, cy + 20); ctx.stroke();
        
        // Radar circle in corner
        ctx.strokeStyle = "rgba(79, 70, 229, 0.15)";
        ctx.beginPath(); ctx.arc(45, 185, 30, 0, Math.PI * 2); ctx.stroke();
        ctx.beginPath(); ctx.arc(45, 185, 15, 0, Math.PI * 2); ctx.stroke();
        
        // Rotating sweep line
        const sweepAngle = (frameCount * 0.03) % (Math.PI * 2);
        ctx.strokeStyle = "rgba(79, 70, 229, 0.4)";
        ctx.beginPath();
        ctx.moveTo(45, 185);
        ctx.lineTo(45 + Math.cos(sweepAngle) * 30, 185 + Math.sin(sweepAngle) * 30);
        ctx.stroke();
        
        // 4. Live digital date/timestamp
        const now = new Date();
        const dateStr = now.toLocaleDateString();
        const timeStr = now.toLocaleTimeString([], { hour12: false });
        ctx.font = "8px 'Space Grotesk'";
        ctx.fillStyle = "rgba(15, 23, 42, 0.6)";
        ctx.fillText(`DATE: ${dateStr}`, 12, canvas.height - 20);
        ctx.fillText(`TIME: ${timeStr}`, 12, canvas.height - 10);
        
        // 5. Signal quality metric
        ctx.fillText("SIGNAL: 100% (SECURE BRIDGE)", canvas.width - 130, canvas.height - 10);
        
        requestAnimationFrame(draw);
    }
    
    requestAnimationFrame(draw);
    
    // --- AUTONOMOUS ALPR SCAN SIMULATOR ---
    // Every 12-15 seconds, let's simulate a random walk-in car entering the facility!
    // This makes the admin monitor screen look incredibly alive and completely automated.
    function simulateIncomingCar() {
        const plates = ["GJ01XY5555", "MH12AB9988", "RJ14CA2233", "DL3CYY0007", "GJ03ZZ4411", "KA05MK8888"];
        const randomPlate = plates[Math.floor(Math.random() * plates.length)];
        
        // Let's check if the server is alive first
        if (!metricsData || !metricsData.metrics) {
            setTimeout(simulateIncomingCar, 12000);
            return;
        }
        
        // Display OCR Scanning overlay in camera feed
        const bbox = document.getElementById("hudBoundingBox");
        const tag = document.getElementById("bboxPlateText");
        
        tag.textContent = "ALPR OCR: SCANNING...";
        tag.style.backgroundColor = "var(--status-occ)";
        bbox.style.borderColor = "var(--status-occ)";
        bbox.style.opacity = "1";
        
        // Step 1: scan plate bounding box triggers
        setTimeout(() => {
            // Lock plate string
            tag.textContent = `OCR PLATE: ${randomPlate}`;
            tag.style.backgroundColor = "var(--status-avail)";
            bbox.style.borderColor = "var(--status-avail)";
            
            // Step 2: Push API check-in detect post to server
            setTimeout(async () => {
                try {
                    const res = await fetch("/api/alpr/detect", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ plate: randomPlate })
                    });
                    const data = await res.json();
                    
                    if (data.success) {
                        playBeep("success");
                        refreshAdminState();
                        
                        // Briefly update tab to matching building
                        switchAdminTab(data.building_id);
                    } else {
                        playBeep("alert");
                    }
                } catch (e) {
                    console.error("Camera simulated feed API error", e);
                }
                
                // Fade bounding box back out
                setTimeout(() => {
                    bbox.style.opacity = "0";
                }, 3000);
                
            }, 1500);
            
        }, 2000);
        
        // Schedule next random scan
        const nextTime = 12000 + Math.random() * 8000; // between 12 and 20s
        setTimeout(simulateIncomingCar, nextTime);
    }
    
    // Boot incoming car scanning simulation after 10 seconds of idle command deck
    setTimeout(simulateIncomingCar, 8000);
}

// --- LOG FILTER CONTROLLER ---
let activeLogFilter = 'all';

function filterLogs(type) {
    activeLogFilter = type;
    
    // Update active button states
    document.querySelectorAll('.log-filter-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelector(`.log-filter-btn.filter-${type}`).classList.add('active');
    
    // Apply filter to existing log lines
    const lines = document.querySelectorAll('#syslogTerminal .syslog-line');
    lines.forEach(line => {
        if (type === 'all') {
            line.classList.remove('syslog-hidden');
        } else {
            if (line.classList.contains(`syslog-${type}`)) {
                line.classList.remove('syslog-hidden');
            } else {
                line.classList.add('syslog-hidden');
            }
        }
    });
    
    playBeep('action');
}

// --- PHYSICAL CAMERA STREAM INTEGRATION ---
function toggleCameraSource() {
    const mode = document.getElementById("camModeSelect").value;
    const addrRow = document.getElementById("espAddressRow");
    const streamImg = document.getElementById("physicalCameraStream");
    const label = document.getElementById("camLabelTag");
    
    if (mode === "simulated") {
        addrRow.style.display = "none";
        streamImg.style.display = "none";
        streamImg.src = "";
        label.textContent = "CAM_01 | SIMULATOR";
        playBeep("action");
    } else {
        addrRow.style.display = "flex";
        // Pre-populate input with saved IP
        const savedIp = localStorage.getItem("esp32_ip") || "";
        document.getElementById("espIpInput").value = savedIp;
        playBeep("action");
    }
}

function connectPhysicalCamera() {
    const ipInput = document.getElementById("espIpInput");
    const ip = ipInput.value.trim();
    const streamImg = document.getElementById("physicalCameraStream");
    const label = document.getElementById("camLabelTag");
    
    if (!ip) {
        alert("Please enter a valid ESP32 IP address or stream URL!");
        return;
    }
    
    // Save to localstorage
    localStorage.setItem("esp32_ip", ip);
    
    // POST the IP to Flask proxy backend
    fetch("/api/camera/set_ip", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ ip: ip })
    })
    .then(response => response.json())
    .then(data => {
        const targetIp = data.success ? data.ip : ip;
        // Set source to Flask broadcast proxy endpoint
        const streamUrl = "/video_feed?t=" + Date.now();
        streamImg.src = streamUrl;
        streamImg.style.display = "block";
        label.textContent = `CAM_01 | LIVE (PROXIED): ${targetIp}`;
        
        // Insert connecting notice into operator log
        const term = document.getElementById("syslogTerminal");
        if (term) {
            const line = document.createElement("div");
            line.className = "syslog-line syslog-info";
            const now = new Date();
            const ts = now.toLocaleTimeString([], { hour12: false });
            line.textContent = `[${ts}] [INFO] Proxy connection initialized: Stream routed through Flask server to ${streamUrl}`;
            term.appendChild(line);
            term.scrollTop = term.scrollHeight;
        }
        playBeep("success");
    })
    .catch(err => {
        console.error("Error setting camera IP:", err);
        const streamUrl = "/video_feed?t=" + Date.now();
        streamImg.src = streamUrl;
        streamImg.style.display = "block";
        label.textContent = `CAM_01 | LIVE (PROXIED): ${ip}`;
        
        // Insert connecting notice into operator log
        const term = document.getElementById("syslogTerminal");
        if (term) {
            const line = document.createElement("div");
            line.className = "syslog-line syslog-info";
            const now = new Date();
            const ts = now.toLocaleTimeString([], { hour12: false });
            line.textContent = `[${ts}] [INFO] Proxy connection initialized (offline fallback): Stream routed to ${streamUrl}`;
            term.appendChild(line);
            term.scrollTop = term.scrollHeight;
        }
        playBeep("success");
    });
}
