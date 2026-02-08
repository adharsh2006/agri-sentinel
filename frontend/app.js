const API_URL = "http://localhost:9000";

// Chart Config
let anomalyChart;
let dataPoints = 0;
let pollingInterval;

function initChart() {
    const ctx = document.getElementById('anomalyChart').getContext('2d');
    const gradient = ctx.createLinearGradient(0, 0, 0, 300);
    gradient.addColorStop(0, 'rgba(14, 165, 233, 0.4)');
    gradient.addColorStop(1, 'rgba(14, 165, 233, 0.0)');

    anomalyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Anomaly Score',
                data: [],
                borderColor: '#0ea5e9',
                backgroundColor: gradient,
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { display: false },
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    ticks: { color: '#94a3b8' }
                }
            },
            plugins: { legend: { display: false } },
            animation: { duration: 0 } // Performance optimization
        }
    });
}

// Farm Map Generation
function initMap() {
    const grid = document.getElementById('farmGrid');
    grid.innerHTML = '';
    for (let i = 0; i < 100; i++) {
        const cell = document.createElement('div');
        cell.className = 'grid-cell cell-crop';
        const sentinels = [0, 9, 45, 90, 99];
        if (sentinels.includes(i)) {
            cell.classList.remove('cell-crop');
            cell.classList.add('cell-sentinel');
            cell.id = `sentinel-${i}`;
        }
        grid.appendChild(cell);
    }
}

// Check for Anomaly Status & Update Dashboard
async function checkTrigger() {
    try {
        const response = await fetch(`${API_URL}/check_trigger`);
        const data = await response.json();

        // Update Gauges with Real Hardware Data!
        // data.telemetry contains {ppm, temp, hum, anomaly_score}
        if (data.telemetry) {
            updateDashboard(data.telemetry);
        } else {
            document.getElementById('systemStatus').innerText = "WAITING FOR HARDWARE...";
            document.getElementById('systemStatus').style.color = "var(--warning)";
        }

        if (data.triggered) {
            activateFieldMode();
        } else {
            // Auto-Close if system is healthy/reset
            const fieldMode = document.getElementById('fieldMode');
            if (!fieldMode.classList.contains('hidden')) {
                fieldMode.classList.add('hidden');
                // Stop camera to save battery/resources
                if (cameraStream) {
                    cameraStream.getTracks().forEach(track => track.stop());
                    cameraStream = null;
                }
                // Reload to clear Chart/Status if needed, or just let it be
            }
        }
    } catch (e) {
        console.error("Connection lost", e);
        const statusEl = document.getElementById('systemStatus');
        statusEl.innerText = "CONN ERR: " + e.message;
        statusEl.style.color = "var(--danger)";
        statusEl.title = "Check Console (F12) for details";
    }
}

function updateDashboard(telemetry) {
    // 1. Update Text Metrics
    document.getElementById('currentPPM').innerText = telemetry.ppm.toFixed(0);
    document.getElementById('currentTemp').innerText = telemetry.temp.toFixed(1);

    // 2. Update Status Indicator
    const statusEl = document.getElementById('systemStatus');
    statusEl.innerText = "HARDWARE ONLINE: Receiving Data";
    statusEl.style.color = "var(--success)";

    // 3. Update Chart
    const now = new Date().toLocaleTimeString();
    if (anomalyChart) {
        anomalyChart.data.labels.push(now);
        anomalyChart.data.datasets[0].data.push(telemetry.anomaly_score);

        // Keep only last 50 points
        if (anomalyChart.data.labels.length > 50) {
            anomalyChart.data.labels.shift();
            anomalyChart.data.datasets[0].data.shift();
        }
        anomalyChart.update();
    }
}

function activateFieldMode() {
    const fieldMode = document.getElementById('fieldMode');
    if (fieldMode.classList.contains('hidden')) {
        fieldMode.classList.remove('hidden');
        startCamera();

        // Highlight logic
        const el = document.getElementById('sentinel-45');
        if (el) el.classList.add('cell-anomaly');
    }
}

async function startCamera() {
    try {
        if (!cameraStream) {
            const constraints = { video: { facingMode: "environment" } };
            cameraStream = await navigator.mediaDevices.getUserMedia(constraints);
            const video = document.getElementById('cameraFeed');
            video.srcObject = cameraStream;
        }
    } catch (e) {
        console.error("Camera denied", e);
        alert("Camera access required for Field Mode Diagnosis");
    }
}

async function captureAndDiagnose() {
    const video = document.getElementById('cameraFeed');
    const canvas = document.getElementById('cameraCanvas');
    const context = canvas.getContext('2d');

    // Set canvas dimensions to video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    // Get Base64
    const imageData = canvas.toDataURL('image/jpeg');

    // Update UI
    document.getElementById('captureBtn').innerText = "Analyzing...";
    document.getElementById('captureBtn').disabled = true;

    try {
        const response = await fetch(`${API_URL}/diagnosis`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image_base64: imageData })
        });

        const result = await response.json();
        showResult(result);
    } catch (e) {
        console.error(e);
        alert("Diagnosis failed");
    } finally {
        document.getElementById('captureBtn').innerText = "🔍 ANALYZE PLANT";
        document.getElementById('captureBtn').disabled = false;
    }
}

function showResult(result) {
    const box = document.getElementById('diagnosisResult');
    box.classList.remove('hidden');
    document.getElementById('diseaseLabel').innerText = result.label;
    document.getElementById('confidenceVal').innerText = (result.confidence * 100).toFixed(1) + "%";

    const actionPlan = document.getElementById('actionPlan');
    actionPlan.innerHTML = getActionPlan(result.label);
}

function getActionPlan(label) {
    if (label === 'Healthy') return `<p style="color:var(--success)">No action needed. Continue monitoring.</p>`;
    return `<p style="color:var(--warning)">ACTION: Isolate plant immediately. Apply organic pesticide (Formula C).</p>`;
}

async function resetDemo() {
    // Hard reset endpoint
    await fetch(`${API_URL}/reset`, { method: 'POST' });
    location.reload();
}

window.onload = () => {
    try {
        initChart();
    } catch (e) {
        console.error("Chart.js failed to load (Check Internet?):", e);
        document.getElementById('anomalyChart').parentNode.innerHTML = "<p style='color:red; text-align:center; padding:20px'>Chart Error: Check Internet Connection</p>";
    }

    initMap();

    if (document.getElementById('captureBtn')) {
        document.getElementById('captureBtn').onclick = captureAndDiagnose;
    }

    if (document.getElementById('resetBtn')) {
        document.getElementById('resetBtn').onclick = resetDemo;
    }

    const fileInput = document.getElementById('fileInput');
    if (fileInput) {
        fileInput.onchange = handleFileUpload;
    }

    // Poll every 1s - THIS MUST RUN
    if (!pollingInterval) {
        pollingInterval = setInterval(checkTrigger, 1000);
        console.log("Polling Started...");
    }
};

async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Show preview (optional, or just reuse video element/canvas)
    const reader = new FileReader();
    reader.onload = async function (e) {
        const imageData = e.target.result; // Base64 string

        // Update UI state
        document.querySelector('.btn-upload').innerText = "Analyzing Upload...";

        try {
            const response = await fetch(`${API_URL}/diagnosis`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ image_base64: imageData })
            });

            const result = await response.json();
            showResult(result);
        } catch (e) {
            console.error(e);
            alert("Diagnosis failed");
        } finally {
            document.querySelector('.btn-upload').innerText = "📂 UPLOAD IMAGE";
            // Clear input so same file can be selected again if needed
            event.target.value = '';
        }
    };
    reader.readAsDataURL(file);
}

async function simulateAlert() {
    try {
        await fetch(`${API_URL}/telemetry`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                node_id: "node_simulation",
                ppm: 500.0, // Trigger Level
                hum: 50.0,
                temp: 25.0
            })
        });
        console.log("Simulated critical gas level sent.");
    } catch (e) {
        alert("Failed to send simulation signal");
    }
}
