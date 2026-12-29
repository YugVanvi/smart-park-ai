// --- APPLICATION STATE ---
let currentVehicleSize = "M";
let currentBuildingId = "A";
let driverLocation = "downtown";
let activeReservation = null;
let buildingsData = {};
let currentSlots = [];
let pollingTimer = null;

// --- GEOLOCATION HUD MAP COORDINATES ---
const MAP_NODES = {
    car: { x: 170, y: 75, name: "Your Car" },
    A: { x: 60, y: 35, name: "Hub Alpha" },
    B: { x: 280, y: 40, name: "Hub Beta" },
    C: { x: 140, y: 120, name: "Hub Plaza" }
};

// --- INITIALIZATION ---
document.addEventListener("DOMContentLoaded", () => {
    // 1. Clock Setup
    initClock();
    
    // 2. Load Driver Location coordinates & drawing
    updateDriverLocation();
    
    // 3. Fetch Initial Data and load layouts
    refreshSystemState();
    
    // 4. Start Live long-polling sync (every 4 seconds) to represent a live IoT stream
    pollingTimer = setInterval(refreshSystemState, 4000);
    
    // 5. Setup Keyboard listener for custom sounds
    document.addEventListener("click", (e) => {
        if (e.target.closest(".vehicle-card") || e.target.closest(".building-card") || e.target.closest(".parking-slot.available")) {
            playBeep("click");
        }
    });
});

// --- CLOCK CONTROLLER ---
function initClock() {
    const clockEl = document.getElementById("systemClock");
    setInterval(() => {
        const now = new Date();
        clockEl.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }, 1000);
}

// --- GPS HUD VECTOR MAP DRAWER ---
function updateDriverLocation() {
    const selector = document.getElementById("locationSelect");
    driverLocation = selector.value;
    
    // Update car simulated coordinates
    if (driverLocation === "highway") {
        MAP_NODES.car.x = 240;
        MAP_NODES.car.y = 30;
    } else if (driverLocation === "westside") {
        MAP_NODES.car.x = 100;
        MAP_NODES.car.y = 110;
    } else { // downtown (central)
        MAP_NODES.car.x = 170;
        MAP_NODES.car.y = 75;
    }
    
    playBeep("hud");
    drawHUDMap();
    
    // If locations update, distance ratios change! Let's update building details.
    if (buildingsData && Object.keys(buildingsData).length > 0) {
        recalculateDistances();
    }
}

function drawHUDMap() {
    const canvas = document.getElementById("hudMapCanvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    
    // Clear and set light HUD theme
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#f8fafc";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw radar grid lines
    ctx.strokeStyle = "rgba(99, 102, 241, 0.08)";
    ctx.lineWidth = 1;
    for (let i = 20; i < canvas.width; i += 40) {
        ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, canvas.height); ctx.stroke();
    }
    for (let j = 20; j < canvas.height; j += 40) {
        ctx.beginPath(); ctx.moveTo(0, j); ctx.lineTo(canvas.width, j); ctx.stroke();
    }
    
    // Draw radar rings around nodes
    ctx.strokeStyle = "rgba(79, 70, 229, 0.08)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(MAP_NODES.A.x, MAP_NODES.A.y, 25, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(MAP_NODES.B.x, MAP_NODES.B.y, 25, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(MAP_NODES.C.x, MAP_NODES.C.y, 25, 0, Math.PI * 2); ctx.stroke();
    
    // Draw paths connecting points
    ctx.strokeStyle = "rgba(15, 23, 42, 0.08)";
    ctx.lineWidth = 2;
    ctx.setLineDash([4, 4]);
    
    // A to B path
    ctx.beginPath(); ctx.moveTo(MAP_NODES.A.x, MAP_NODES.A.y); ctx.lineTo(MAP_NODES.B.x, MAP_NODES.B.y); ctx.stroke();
    // B to C path
    ctx.beginPath(); ctx.moveTo(MAP_NODES.B.x, MAP_NODES.B.y); ctx.lineTo(MAP_NODES.C.x, MAP_NODES.C.y); ctx.stroke();
    // C to A path
    ctx.beginPath(); ctx.moveTo(MAP_NODES.C.x, MAP_NODES.C.y); ctx.lineTo(MAP_NODES.A.x, MAP_NODES.A.y); ctx.stroke();
    ctx.setLineDash([]);
    
    // Draw glowing routing path from Car to RECOMMENDED/SELECTED building
    ctx.strokeStyle = "rgba(2, 132, 199, 0.8)";
    ctx.lineWidth = 2.5;
    ctx.shadowColor = "rgba(2, 132, 199, 0.3)";
    ctx.shadowBlur = 6;
    
    const targetNode = MAP_NODES[currentBuildingId];
    if (targetNode) {
        ctx.beginPath();
        ctx.moveTo(MAP_NODES.car.x, MAP_NODES.car.y);
        ctx.lineTo(targetNode.x, targetNode.y);
        ctx.stroke();
    }
    
    // Reset shadow for text and other elements
    ctx.shadowBlur = 0;
    ctx.shadowColor = "transparent";
    
    // Draw Building Nodes (Hubs)
    Object.keys(MAP_NODES).forEach(key => {
        if (key === 'car') return;
        const node = MAP_NODES[key];
        const isActive = (key === currentBuildingId);
        
        // Outer ring
        ctx.fillStyle = isActive ? "rgba(2, 132, 199, 0.15)" : "rgba(15, 23, 42, 0.05)";
        ctx.strokeStyle = isActive ? "#0284c7" : "rgba(15, 23, 42, 0.2)";
        ctx.lineWidth = 1.5;
        
        ctx.beginPath();
        ctx.arc(node.x, node.y, 8, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        
        // Inner core
        ctx.fillStyle = isActive ? "#0284c7" : "#94a3b8";
        ctx.beginPath();
        ctx.arc(node.x, node.y, 3, 0, Math.PI * 2);
        ctx.fill();
        
        // Node labels
        ctx.font = "bold 9px 'Space Grotesk'";
        ctx.fillStyle = isActive ? "#0284c7" : "#64748b";
        ctx.fillText(node.name, node.x - 24, node.y - 14);
    });
    
    // Draw Driver Car (Glowing Blue Node)
    ctx.fillStyle = "rgba(79, 70, 229, 0.25)";
    ctx.strokeStyle = "#4f46e5";
    ctx.lineWidth = 2;
    ctx.shadowColor = "rgba(79, 70, 229, 0.4)";
    ctx.shadowBlur = 8;
    
    ctx.beginPath();
    ctx.arc(MAP_NODES.car.x, MAP_NODES.car.y, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    
    // Car Label
    ctx.shadowBlur = 0;
    ctx.font = "bold 9px 'Space Grotesk'";
    ctx.fillStyle = "#4f46e5";
    ctx.fillText("GPS LOC (YOU)", MAP_NODES.car.x - 30, MAP_NODES.car.y + 22);
}

function recalculateDistances() {
    // Modify simulated distances dynamically depending on which starting location is chosen!
    // This gives a marvelous illusion of GPS recalculation on a static screen.
    let modifierA = 1.0, modifierB = 1.0, modifierC = 1.0;
    
    if (driverLocation === "highway") {
        modifierA = 3.5;  // far from downtown A
        modifierB = 0.2;  // extremely close to highway transit B!
        modifierC = 2.0;  // medium from plaza C
    } else if (driverLocation === "westside") {
        modifierA = 2.2;
        modifierB = 2.8;
        modifierC = 0.5;  // extremely close to tech plaza C!
    } else { // downtown (central)
        modifierA = 0.4;  // very close to A!
        modifierB = 1.2;
        modifierC = 2.5;
    }
    
    // Update local dataset
    buildingsData["A"].distance = parseFloat((0.4 * modifierA).toFixed(1));
    buildingsData["A"].duration = Math.max(1, Math.round(2 * modifierA));
    
    buildingsData["B"].distance = parseFloat((1.2 * modifierB).toFixed(1));
    buildingsData["B"].duration = Math.max(1, Math.round(5 * modifierB));
    
    buildingsData["C"].distance = parseFloat((2.5 * modifierC).toFixed(1));
    buildingsData["C"].duration = Math.max(1, Math.round(8 * modifierC));
    
    // Re-render building recommendations sorted by proximity!
    renderBuildingsGrid();
}

// --- STATE SYNC & API CONSUMERS ---
async function refreshSystemState() {
    try {
        // Fetch global counts & building parameters
        const res = await fetch(`/api/status?size=${currentVehicleSize}`);
        const data = await res.json();
        
        if (data.success) {
            buildingsData = data.buildings;
            
            // Recalculate proximity metrics based on driver location
            recalculateDistances();
            
            // Update active building slots grid
            fetchAndRenderSlots(currentBuildingId);
        }
    } catch (e) {
        console.error("API sync failure. Server offline?", e);
    }
}

// Render building list sorted by distance
function renderBuildingsGrid() {
    const grid = document.getElementById("buildingsGrid");
    if (!grid) return;
    
    // Convert buildings object to list and sort by distance
    const bList = Object.keys(buildingsData).map(key => {
        return { id: key, ...buildingsData[key] };
    }).sort((a, b) => a.distance - b.distance);
    
    // Clear and build HTML
    grid.innerHTML = "";
    
    bList.forEach((b, index) => {
        const isActive = (b.id === currentBuildingId);
        const isBestMatch = (index === 0); // Nearest is recommended
        const totalMatchingAvail = b.compatible_available;
        const totalCap = b.counts.S.total + b.counts.M.total + b.counts.L.total;
        
        let platePrefText = "";
        if (b.pref_state === "GJ") platePrefText = "GJ Plate Preference";
        else if (b.pref_state === "MH") platePrefText = "MH/RJ Transit Pref";
        else platePrefText = "Premium Business Park";

        const card = document.createElement("div");
        card.className = `glass-card building-card ${isActive ? 'active' : ''}`;
        card.onclick = () => selectBuilding(b.id);
        card.id = `building-card-${b.id}`;
        
        card.innerHTML = `
            <div class="building-info-header">
                <div>
                    <h4>${b.id === 'A' ? 'Building A' : b.id === 'B' ? 'Building B' : 'Building C'}</h4>
                    <span class="building-tag-label">${platePrefText}</span>
                </div>
                ${isBestMatch ? '<span class="best-match-badge"><i class="fa-solid fa-star"></i> BEST PROXIMITY</span>' : ''}
            </div>
            <div class="building-metrics">
                <span><i class="fa-solid fa-road"></i>${b.distance} km</span>
                <span><i class="fa-solid fa-clock"></i>${b.duration} mins</span>
            </div>
            <hr class="cyber-divider">
            <div class="availability-display">
                <span class="avail-label-tag">SLOTS MATCHING SIZE:</span>
                <div class="slots-left-badge">
                    <span class="pulsing-avail-dot ${totalMatchingAvail === 0 ? 'red-dot' : ''}"></span>
                    <span class="avail-count-text ${totalMatchingAvail === 0 ? 'text-red' : ''}">${totalMatchingAvail}</span>
                    <span class="avail-total-text">/${b.counts[currentVehicleSize].total}</span>
                </div>
            </div>
        `;
        grid.appendChild(card);
    });
}

async function fetchAndRenderSlots(buildingId) {
    try {
        const res = await fetch(`/api/slots/${buildingId}`);
        const data = await res.json();
        
        if (data.success) {
            currentSlots = data.slots;
            
            // Set header labels
            document.getElementById("currentBuildingName").textContent = data.name;
            const tagEl = document.getElementById("currentBuildingTag");
            const bMeta = buildingsData[buildingId];
            
            if (bMeta && bMeta.pref_state) {
                tagEl.textContent = `${bMeta.pref_state} Preferred`;
                tagEl.style.display = "inline-block";
            } else {
                tagEl.style.display = "none";
            }
            
            renderSlotsGrid();
        }
    } catch (e) {
        console.error(`Failed to fetch slots for building ${buildingId}`, e);
    }
}

function renderSlotsGrid() {
    const grid = document.getElementById("slotsGrid");
    if (!grid) return;
    
    grid.innerHTML = "";
    
    // Find the "best" (first available compatible) slot to auto-suggest
    const bestSlot = currentSlots.find(slot => {
        if (slot.status !== "available") return false;
        if (currentVehicleSize === "S") return true;
        if (currentVehicleSize === "M" && (slot.size === "M" || slot.size === "L")) return true;
        if (currentVehicleSize === "L" && slot.size === "L") return true;
        return false;
    });
    
    currentSlots.forEach(slot => {
        const slotDiv = document.createElement("div");
        slotDiv.id = `slot-${slot.id}`;
        
        // 1. Determine vehicle size compatibility
        let sizeCompatible = false;
        if (currentVehicleSize === "S") {
            sizeCompatible = true;
        } else if (currentVehicleSize === "M" && (slot.size === "M" || slot.size === "L")) {
            sizeCompatible = true;
        } else if (currentVehicleSize === "L" && slot.size === "L") {
            sizeCompatible = true;
        }
        
        // 2. Override status class if locked (incompatible for selected vehicle)
        let displayStatus = slot.status;
        if (!sizeCompatible) {
            displayStatus = "locked";
        }
        
        const isRecommended = (bestSlot && slot.id === bestSlot.id);
        slotDiv.className = `parking-slot ${displayStatus}${isRecommended ? ' recommended' : ''}`;
        
        // Icon matching slot capacity size
        let sizeIcon = "fa-solid fa-car";
        if (slot.size === "S") sizeIcon = "fa-solid fa-motorcycle";
        else if (slot.size === "L") sizeIcon = "fa-solid fa-truck-pickup";
        
        // Inner visual item depending on status
        let visualContent = "";
        let clickAction = "";
        
        if (displayStatus === "available") {
            visualContent = `<i class="${sizeIcon}"></i>`;
            if (isRecommended) {
                visualContent += `<span class="best-badge"><i class="fa-solid fa-star"></i> RECOMMENDED</span>`;
            }
            clickAction = `onclick="openReservationModal('${slot.id}', '${slot.size}')"`;
        } else if (displayStatus === "occupied") {
            // HIDE occupied license plate text for everyday driver simplicity and privacy
            visualContent = `<i class="fa-solid fa-car-side"></i>`;
            clickAction = `onclick="adminSimulateExitDirect('${slot.id}')"`;
        } else if (displayStatus === "reserved") {
            visualContent = `<i class="fa-solid fa-ticket"></i>`;
            if (activeReservation && activeReservation.slot_id === slot.id) {
                clickAction = `onclick="openTicketModal()"`;
            }
        } else if (displayStatus === "locked") {
            visualContent = `<i class="fa-solid fa-lock"></i>`;
        }
        
        slotDiv.innerHTML = `
            <div class="slot-top-row">
                <span class="slot-code">${slot.id}</span>
                <span class="slot-size-indicator">${slot.size}</span>
            </div>
            <div class="slot-visual-content">
                ${visualContent}
            </div>
            <span class="slot-status-label">${displayStatus}</span>
        `;
        
        // Set click handler
        if (clickAction) {
            slotDiv.setAttribute("onclick", clickAction.split('onclick=')[1].replace(/"/g, ''));
        }
        
        grid.appendChild(slotDiv);
    });
}

// --- CONTROLLER HANDLERS ---
function selectVehicleSize(size) {
    currentVehicleSize = size;
    
    // Update active class on cards
    document.querySelectorAll(".vehicle-card").forEach(card => card.classList.remove("active"));
    document.getElementById(`vehicle-card-${size}`).classList.add("active");
    
    // Update description text dynamically
    const textEl = document.getElementById("compatibilityText");
    if (size === "S") {
        textEl.textContent = "Compact Class (S) fits in Hatchback, Sedan, and SUV slots. Full layout accessible!";
    } else if (size === "M") {
        textEl.textContent = "Medium Class (M) vehicles fit in Medium & Large spaces. Small spaces are filtered out.";
    } else {
        textEl.textContent = "Large Class (L) vehicles fit ONLY in Large spaces. Small and Medium spaces are filtered out.";
    }
    
    playBeep("click");
    refreshSystemState();
}

function selectBuilding(buildingId) {
    currentBuildingId = buildingId;
    
    // Update active class on building recommendation card displays
    document.querySelectorAll(".building-card").forEach(card => card.classList.remove("active"));
    const cardEl = document.getElementById(`building-card-${buildingId}`);
    if (cardEl) cardEl.classList.add("active");
    
    playBeep("click");
    drawHUDMap();
    fetchAndRenderSlots(buildingId);
}

// --- RESERVATION FLOW HANDLERS ---
function openReservationModal(slotId, slotSize) {
    playBeep("click");
    document.getElementById("modalSlotId").textContent = slotId;
    
    const sizeName = slotSize === "S" ? "SMALL (S)" : slotSize === "M" ? "MEDIUM (M)" : "LARGE (L)";
    document.getElementById("modalVehicleSizeBadge").textContent = sizeName;
    
    // Pre-fill license plate input from localStorage if saved
    const savedPlate = localStorage.getItem("saved_plate") || "";
    document.getElementById("plateInput").value = savedPlate;
    
    document.getElementById("reservationModal").classList.add("show");
}

function closeReservationModal() {
    document.getElementById("reservationModal").classList.remove("show");
    playBeep("click");
}

function formatPlateInput(input) {
    // Strip whitespace, force uppercase
    let val = input.value.toUpperCase().replace(/\s+/g, '');
    input.value = val;
}

async function submitReservation(event) {
    event.preventDefault();
    
    const slotId = document.getElementById("modalSlotId").textContent;
    const plate = document.getElementById("plateInput").value.trim().toUpperCase();
    
    // Save license plate to localStorage for pre-filling subsequent bookings
    localStorage.setItem("saved_plate", plate);
    
    if (!plate) {
        alert("Please enter a valid license plate!");
        return;
    }
    
    try {
        const response = await fetch("/api/reserve", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                building_id: currentBuildingId,
                slot_id: slotId,
                vehicle_size: currentVehicleSize,
                plate: plate
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            activeReservation = data.reservation;
            playBeep("success");
            
            // Close reservation form modal
            document.getElementById("reservationModal").classList.remove("show");
            
            // Populate Ticket Confirmation Modal
            document.getElementById("ticketBuilding").textContent = activeReservation.building_name;
            document.getElementById("ticketSlot").textContent = activeReservation.slot_id;
            document.getElementById("ticketPlate").textContent = activeReservation.plate;
            document.getElementById("ticketSize").textContent = activeReservation.vehicle_size === "S" ? "SMALL (S)" : activeReservation.vehicle_size === "M" ? "MEDIUM (M)" : "LARGE (L)";
            document.getElementById("ticketPassId").textContent = activeReservation.id;
            
            // Log entry into simulation console
            addSimulationLog(`[GATE PASS] Generated Pass ID ${activeReservation.id} for Slot ${activeReservation.slot_id} [Plate: ${activeReservation.plate}]`, "success");
            
            // Open ticket modal
            setTimeout(() => {
                openTicketModal();
            }, 300);
            
            // Instantly sync grid display
            refreshSystemState();
        } else {
            playBeep("error");
            alert("Reservation failed: " + data.error);
        }
    } catch (e) {
        console.error("Failed to connect to API to reserve spot", e);
        playBeep("error");
    }
}

function openTicketModal() {
    document.getElementById("ticketModal").classList.add("show");
    playBeep("success");
}

function closeTicketModal() {
    document.getElementById("ticketModal").classList.remove("show");
    playBeep("click");
}

async function triggerCancelFromTicket() {
    if (!activeReservation) return;
    
    const resId = activeReservation.id;
    const slotId = activeReservation.slot_id;
    
    if (confirm(`Are you sure you want to cancel the reservation for Slot ${slotId}?`)) {
        try {
            const response = await fetch("/api/cancel", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ reservation_id: resId })
            });
            const data = await response.json();
            
            if (data.success) {
                addSimulationLog(`[GATE PASS] Revoked Pass ID ${resId} for Slot ${slotId}`, "error");
                activeReservation = null;
                playBeep("error");
                
                closeTicketModal();
                refreshSystemState();
            }
        } catch (e) {
            console.error("API error cancelling reservation", e);
        }
    }
}

// --- ADMIN TERMINAL SIMULATOR FUNCTIONS ---
function toggleAdminPanel() {
    const deck = document.getElementById("adminDeck");
    deck.classList.toggle("collapsed");
    playBeep("click");
}

// Admin logs inside simulated deck console
function addSimulationLog(text, type = "normal") {
    const logsEl = document.getElementById("terminalLogs");
    if (!logsEl) return;
    
    const now = new Date();
    const timeStr = now.toLocaleTimeString([], { hour12: false });
    
    const logLine = document.createElement("div");
    logLine.className = `log-line log-${type}`;
    logLine.textContent = `[${timeStr}] ${text}`;
    
    logsEl.appendChild(logLine);
    logsEl.scrollTop = logsEl.scrollHeight; // Auto scroll
}

function clearGateLogs() {
    const logsEl = document.getElementById("terminalLogs");
    if (!logsEl) return;
    logsEl.innerHTML = '<div class="log-line">[SYSTEM] Gate camera logs cleared. Standby...</div>';
    playBeep("click");
}

// Simulates the physical ALPR scanner at the entrance gate!
async function triggerAlprSimulation() {
    const plateInput = document.getElementById("simPlate");
    if (!plateInput) return;
    const plate = plateInput.value.trim().toUpperCase();
    
    if (!plate) {
        alert("Please enter a license plate to simulate ALPR OCR detection!");
        playBeep("error");
        return;
    }
    
    addSimulationLog(`[ALPR CAM] Processing live frame for vehicle plate: '${plate}'...`, "info");
    playBeep("hud");
    
    try {
        const response = await fetch("/api/alpr/detect", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ plate: plate })
        });
        const data = await response.json();
        
        if (data.success) {
            playBeep("success");
            
            // If current user is reservation holder, clear local reservation so it updates clean
            if (activeReservation && activeReservation.plate === plate) {
                activeReservation = null;
            }
            
            addSimulationLog(`[ALPR WEB BRIDGE] Access GRANTED! Routing: ${data.building_name} -> Bay ${data.slot_id} [${data.type.toUpperCase()}]`, "success");
            
            // Set current building to visualizer to let user inspect
            selectBuilding(data.building_id);
            
            // Refresh slots grid display
            refreshSystemState();
            plateInput.value = "";
        } else {
            playBeep("error");
            addSimulationLog(`[ALPR CAM] Access DENIED: ${data.reason} - ${data.message}`, "error");
        }
    } catch (e) {
        addSimulationLog(`[ALPR WEB BRIDGE] Connection failure: Could not reach Flask API!`, "error");
        console.error(e);
    }
}

// Click occupied slot directly in web portal to simulate vehicle exiting facility!
async function adminSimulateExitDirect(slotId) {
    if (confirm(`Simulate vehicle departing Slot ${slotId} and leaving facility?`)) {
        try {
            const response = await fetch("/api/release-slot", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    building_id: currentBuildingId,
                    slot_id: slotId
                })
            });
            const data = await response.json();
            
            if (data.success) {
                playBeep("success");
                addSimulationLog(`[GATE EXIT] Vehicle exited. Slot ${slotId} has been vacated.`, "success");
                refreshSystemState();
            }
        } catch (e) {
            console.error("API error releasing occupied slot", e);
        }
    }
}

// Admin simulated exit using floating terminal panel
async function triggerSimulatedExit() {
    // Find the first occupied slot in current building to exit
    const occupiedSlot = currentSlots.find(s => s.status === "occupied");
    if (occupiedSlot) {
        adminSimulateExitDirect(occupiedSlot.id);
    } else {
        alert(`No occupied slots in ${buildingsData[currentBuildingId].name} to release!`);
        playBeep("error");
    }
}
