/**
 * IoT Real-Time Data Display
 * Updates dashboard with live data from IoT devices
 * Add this to patient-script.js
 */

// ==================== IoT REAL-TIME CONFIGURATION ====================

const IoT_CONFIG = {
    UPDATE_INTERVAL: 5000,  // Update every 5 seconds
    MAX_DATA_POINTS: 20,    // Store last 20 readings
    ALERT_THRESHOLDS: {
        heart_rate_low: 50,
        heart_rate_high: 140,
        spo2_low: 90,
        temperature_high: 38.5,
        temperature_low: 35
    }
};

// Real-time data storage
let iotData = {
    currentMetrics: {},
    dataHistory: [],
    alerts: []
};

// ==================== FETCH LATEST IoT DATA ====================

async function fetchLatestIoTData() {
    try {
        const response = await fetch(`${API_BASE_URL}/iot/latest-data`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) throw new Error('Failed to fetch IoT data');
        
        const data = await response.json();
        
        // Update UI with latest data
        updateIoTDisplay(data);
        
        // Store in history
        iotData.dataHistory.push(data);
        if (iotData.dataHistory.length > IoT_CONFIG.MAX_DATA_POINTS) {
            iotData.dataHistory.shift();
        }
        
        // Check for alerts
        checkHealthAlerts(data);
        
        // Update charts
        updateRealtimeCharts();
        
        return data;
        
    } catch (error) {
        console.error('Error fetching IoT data:', error);
    }
}

// ==================== UPDATE DISPLAY ====================

function updateIoTDisplay(data) {
    // Update metric values
    const metrics = {
        'heart-rate': data.heart_rate || '--',
        'spo2': data.spo2 || '--',
        'temperature': data.temperature || '--',
        'device-status': data.device_connected ? '✅ Connected' : '❌ Offline'
    };
    
    for (const [id, value] of Object.entries(metrics)) {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
            
            // Update status indicators with colors
            if (id === 'heart-rate' && value !== '--') {
                updateHealthStatus('hr-status', value);
            }
            if (id === 'spo2' && value !== '--') {
                updateHealthStatus('spo2-status', value);
            }
            if (id === 'temperature' && value !== '--') {
                updateHealthStatus('temp-status', value);
            }
        }
    }
    
    // Update timestamp
    const timestamp = document.getElementById('last-update-time');
    if (timestamp) {
        timestamp.textContent = new Date().toLocaleTimeString();
    }
    
    iotData.currentMetrics = data;
}

// ==================== HEALTH STATUS INDICATORS ====================

function updateHealthStatus(statusElementId, value) {
    const statusElement = document.getElementById(statusElementId);
    if (!statusElement) return;
    
    let status = 'Normal';
    let color = 'green';
    
    if (statusElementId === 'hr-status') {
        if (value < IoT_CONFIG.ALERT_THRESHOLDS.heart_rate_low) {
            status = 'Low ⚠️';
            color = '#FF9800';
        } else if (value > IoT_CONFIG.ALERT_THRESHOLDS.heart_rate_high) {
            status = 'High 🚨';
            color = '#F44336';
        }
    }
    
    if (statusElementId === 'spo2-status') {
        if (value < IoT_CONFIG.ALERT_THRESHOLDS.spo2_low) {
            status = 'Low Oxygen 🚨';
            color = '#F44336';
        }
    }
    
    if (statusElementId === 'temp-status') {
        if (value > IoT_CONFIG.ALERT_THRESHOLDS.temperature_high) {
            status = 'High Fever 🚨';
            color = '#F44336';
        } else if (value < IoT_CONFIG.ALERT_THRESHOLDS.temperature_low) {
            status = 'Hypothermia ⚠️';
            color = '#FF9800';
        }
    }
    
    statusElement.textContent = status;
    statusElement.style.color = color;
    statusElement.style.fontWeight = 'bold';
}

// ==================== ALERT CHECKING ====================

function checkHealthAlerts(data) {
    const alerts = [];
    
    // Heart rate alerts
    if (data.heart_rate) {
        if (data.heart_rate < IoT_CONFIG.ALERT_THRESHOLDS.heart_rate_low) {
            alerts.push(`⚠️ Low Heart Rate: ${data.heart_rate} BPM`);
        }
        if (data.heart_rate > IoT_CONFIG.ALERT_THRESHOLDS.heart_rate_high) {
            alerts.push(`🚨 High Heart Rate: ${data.heart_rate} BPM - Immediate attention needed`);
        }
    }
    
    // SpO2 alerts
    if (data.spo2) {
        if (data.spo2 < IoT_CONFIG.ALERT_THRESHOLDS.spo2_low) {
            alerts.push(`🚨 Low Oxygen: ${data.spo2}% - CRITICAL`);
        }
    }
    
    // Temperature alerts
    if (data.temperature) {
        if (data.temperature > IoT_CONFIG.ALERT_THRESHOLDS.temperature_high) {
            alerts.push(`⚠️ High Fever: ${data.temperature}°C`);
        }
        if (data.temperature < IoT_CONFIG.ALERT_THRESHOLDS.temperature_low) {
            alerts.push(`⚠️ Hypothermia: ${data.temperature}°C`);
        }
    }
    
    // Fall detection
    if (data.fall_detected) {
        alerts.push(`🚨 FALL DETECTED - Emergency assistance may be needed`);
    }
    
    // Display alerts
    if (alerts.length > 0) {
        displayAlerts(alerts);
        notifyEmergency(alerts);
    }
    
    iotData.alerts = alerts;
}

// ==================== ALERT DISPLAY ====================

function displayAlerts(alerts) {
    const alertContainer = document.getElementById('alert-summary');
    if (!alertContainer) return;
    
    if (alerts.length === 0) {
        alertContainer.innerHTML = '<p>✅ All metrics normal</p>';
        return;
    }
    
    const alertHTML = alerts.map(alert => `
        <div class="alert-item" style="padding: 10px; margin: 5px 0; border-radius: 5px; background: #FFE0E0; border-left: 4px solid #F44336;">
            ${alert}
        </div>
    `).join('');
    
    alertContainer.innerHTML = alertHTML;
}

// ==================== EMERGENCY NOTIFICATION ====================

async function notifyEmergency(alerts) {
    const criticalAlerts = alerts.filter(a => a.includes('🚨'));
    
    if (criticalAlerts.length > 0) {
        // Show browser notification
        if ('Notification' in window && Notification.permission === 'granted') {
            new Notification('🚨 Health Emergency Alert', {
                body: criticalAlerts[0],
                icon: '🏥',
                tag: 'health-alert',
                requireInteraction: true
            });
        }
        
        // Send to backend (notify hospital/emergency)
        try {
            await fetch(`${API_BASE_URL}/emergency/alert`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${authToken}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    alert_type: 'critical',
                    message: criticalAlerts[0],
                    metrics: iotData.currentMetrics
                })
            });
        } catch (error) {
            console.error('Error sending emergency alert:', error);
        }
    }
}

// ==================== REAL-TIME CHART UPDATE ====================

function updateRealtimeCharts() {
    if (iotData.dataHistory.length === 0) return;
    
    // Update trend chart with latest data
    const ctx = document.getElementById('trendChart');
    if (ctx && window.trendChartInstance) {
        const labels = iotData.dataHistory.map((_, i) => `${i + 1}`);
        const heartRateData = iotData.dataHistory.map(d => d.heart_rate || 0);
        const spo2Data = iotData.dataHistory.map(d => d.spo2 || 0);
        
        window.trendChartInstance.data.labels = labels;
        window.trendChartInstance.data.datasets[0].data = heartRateData;
        window.trendChartInstance.data.datasets[1].data = spo2Data;
        window.trendChartInstance.update();
    }
}

// ==================== DEVICE MANAGEMENT ====================

async function registerDevice() {
    const deviceId = document.getElementById('device-id').value;
    const deviceType = document.getElementById('device-type').value;
    
    if (!deviceId) {
        alert('Please enter device ID');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/iot/device/register`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                device_id: deviceId,
                device_type: deviceType
            })
        });
        
        if (response.ok) {
            alert('✅ Device registered successfully! Data will start flowing shortly.');
            document.getElementById('device-id').value = '';
            startRealTimeUpdates();
        } else {
            alert('❌ Failed to register device');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

async function disconnectDevice() {
    try {
        const response = await fetch(`${API_BASE_URL}/iot/device/unregister`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            alert('✅ Device disconnected');
            stopRealTimeUpdates();
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

// ==================== AUTO-UPDATE SYSTEM ====================

let updateInterval = null;

function startRealTimeUpdates() {
    // Request notification permission
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }
    
    // Start fetching data
    if (updateInterval) clearInterval(updateInterval);
    
    fetchLatestIoTData();  // Initial fetch
    
    updateInterval = setInterval(() => {
        fetchLatestIoTData();
    }, IoT_CONFIG.UPDATE_INTERVAL);
    
    console.log('✅ Real-time updates started');
}

function stopRealTimeUpdates() {
    if (updateInterval) {
        clearInterval(updateInterval);
        updateInterval = null;
        console.log('⏹️ Real-time updates stopped');
    }
}

// ==================== EXPORT DATA ====================

function exportIoTData() {
    const dataStr = JSON.stringify(iotData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = `iot-data-${new Date().toISOString()}.json`;
    link.click();
    
    URL.revokeObjectURL(url);
}

// ==================== INITIALIZE ON PAGE LOAD ====================

// Start real-time updates when page loads
window.addEventListener('DOMContentLoaded', () => {
    startRealTimeUpdates();
});

// Stop updates on page unload
window.addEventListener('beforeunload', () => {
    stopRealTimeUpdates();
});
