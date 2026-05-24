// ==================== CONFIGURATION ====================
const API_BASE_URL = 'http://localhost:8000/api';
let currentUser = null;
let patientData = null;
let authToken = localStorage.getItem('authToken');

// ==================== INITIALIZATION ====================
document.addEventListener('DOMContentLoaded', async () => {
    if (!authToken) {
        window.location.href = '/login';
        return;
    }
    
    initializeDashboard();
    await loadUserData();
    loadDashboardData();
    startRealTimeUpdates();
});

function initializeDashboard() {
    // Set active section
    showSection('dashboard');
    
    // Initialize charts
    initializeHealthScoreChart();
    initializeTrendChart();
}

// ==================== AUTHENTICATION ====================
function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userId');
    localStorage.removeItem('selectedInterface');
    window.location.href = '/login';
}

// ==================== USER DATA ====================
async function loadUserData() {
    try {
        const response = await fetch(`${API_BASE_URL}/auth/me`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            logout();
            return;
        }
        
        currentUser = await response.json();
        document.getElementById('user-name').textContent = `Welcome, ${currentUser.username}`;
        
        // Load patient profile linked to this email account
        await loadPatientProfile();
    } catch (error) {
        console.error('Error loading user data:', error);
    }
}

async function loadPatientProfile() {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/my`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            patientData = await response.json();
            localStorage.setItem('patientId', patientData.id);
            updateProfileForm();
        }
    } catch (error) {
        console.error('Error loading patient profile:', error);
    }
}

function updateProfileForm() {
    if (!patientData) return;
    
    document.getElementById('first-name').value = patientData.first_name || '';
    document.getElementById('last-name').value = patientData.last_name || '';
    document.getElementById('age').value = patientData.age || '';
    document.getElementById('gender').value = patientData.gender || 'M';
    document.getElementById('medical-history').value = patientData.medical_history || '';
    document.getElementById('allergies').value = patientData.allergies || '';
}

// ==================== SECTION NAVIGATION ====================
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Remove active from all nav links
    document.querySelectorAll('.nav-menu a').forEach(link => {
        link.classList.remove('active');
    });
    
    // Show selected section
    document.getElementById(sectionId).classList.add('active');
    
    // Add active to nav link
    document.querySelector(`a[href="#${sectionId}"]`)?.classList.add('active');
    
    // Update header title
    const titles = {
        'dashboard': 'Dashboard',
        'health-data': 'Health Data',
        'predictions': 'Health Predictions',
        'doctor-ai': 'Doctor AI',
        'prescriptions': 'Prescriptions',
        'appointments': 'My Appointments',
        'hospitals': 'Find Hospitals',
        'pharmacy': 'Online Pharmacy',
        'blood-bank': 'Blood Bank',
        'family': 'Emergency Contacts',
        'profile': 'My Profile'
    };
    
    document.getElementById('section-title').textContent = titles[sectionId] || 'Dashboard';

    switch(sectionId) {
        case 'health-data':
            loadHealthMetrics();
            break;
        case 'predictions':
            loadPredictions();
            break;
        case 'doctor-ai':
            loadDoctorChatHistory();
            break;
        case 'prescriptions':
            loadPrescriptions();
            break;
        case 'appointments':
            loadAppointments();
            loadHospitalsForBooking();
            break;
        case 'hospitals':
            searchHospitals();
            break;
        case 'blood-bank':
            loadBloodAvailability();
            break;
        case 'family':
            loadFamilyMembers();
            break;
    }
}

// ==================== DASHBOARD ====================
async function loadDashboardData() {
    try {
        const patientId = localStorage.getItem('patientId');
        
        // Load health score
        loadHealthScore(patientId);
        
        // Load real-time metrics
        loadRealtimeMetrics(patientId);
        
        // Load daily summary
        loadDailySummary(patientId);
        
        // Load alerts
        loadAlerts(patientId);
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

async function loadHealthScore(patientId) {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/health-score/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('score-text').textContent = `${data.health_score}/100`;
            
            // Update chart
            healthScoreChart.data.datasets[0].data = [data.health_score, 100 - data.health_score];
            healthScoreChart.update();
        }
    } catch (error) {
        console.error('Error loading health score:', error);
    }
}

async function loadRealtimeMetrics(patientId) {
    try {
        const response = await fetch(`${API_BASE_URL}/iot/data/latest/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Update metrics
            if (data.heart_rate) {
                document.getElementById('heart-rate').textContent = `${data.heart_rate} bpm`;
                const hrStatus = data.heart_rate < 100 ? 'Normal' : 'Elevated';
                document.getElementById('hr-status').textContent = hrStatus;
            }
            
            if (data.spo2) {
                document.getElementById('spo2').textContent = `${data.spo2}%`;
                const spo2Status = data.spo2 >= 95 ? 'Normal' : 'Low';
                document.getElementById('spo2-status').textContent = spo2Status;
                document.getElementById('spo2-status').className = data.spo2 < 90 ? 'metric-status danger' : 'metric-status';
            }
            
            if (data.temperature) {
                document.getElementById('temperature').textContent = `${data.temperature}°C`;
                const tempStatus = (data.temperature >= 36.5 && data.temperature <= 37.5) ? 'Normal' : 'Abnormal';
                document.getElementById('temp-status').textContent = tempStatus;
            }
        }
    } catch (error) {
        console.error('Error loading metrics:', error);
    }
}

async function loadDailySummary(patientId) {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/daily-summary/${patientId}?days=7`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const summaries = await response.json();
            
            // Update trend chart
            if (summaries.length > 0) {
                const labels = summaries.reverse().map(s => s.summary_date);
                const healthScores = summaries.map(s => s.health_score || 0);
                
                trendChart.data.labels = labels;
                trendChart.data.datasets[0].data = healthScores;
                trendChart.update();
            }
        }
    } catch (error) {
        console.error('Error loading daily summary:', error);
    }
}

async function loadAlerts(patientId) {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/alerts/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const alerts = await response.json();
            
            // Update alert count
            const alertCount = alerts.filter(a => !a.is_acknowledged).length;
            document.getElementById('alert-count').textContent = alertCount;
            
            // Display alert summary
            const alertSummary = document.getElementById('alert-summary');
            if (alerts.length === 0) {
                alertSummary.innerHTML = '<p>No alerts</p>';
            } else {
                alertSummary.innerHTML = alerts.slice(0, 3).map(alert => `
                    <div class="alert-item ${alert.alert_type}">
                        <strong>${alert.message}</strong>
                        <p style="font-size: 12px; margin-top: 5px;">
                            ${new Date(alert.alert_timestamp).toLocaleString()}
                        </p>
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading alerts:', error);
    }
}

// ==================== CHARTS ====================
let healthScoreChart, trendChart;

function initializeHealthScoreChart() {
    const ctx = document.getElementById('healthScoreChart').getContext('2d');
    healthScoreChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [75, 25],
                backgroundColor: ['#2563eb', '#e2e8f0'],
                borderColor: '#ffffff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            cutout: '70%'
        }
    });
}

function initializeTrendChart() {
    const ctx = document.getElementById('trendChart').getContext('2d');
    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Health Score',
                data: [],
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.1)',
                tension: 0.3,
                fill: true,
                pointBackgroundColor: '#2563eb',
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: 5
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: true
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}

// ==================== DEVICE MANAGEMENT ====================
async function connectDevice() {
    const deviceId = document.getElementById('device-id').value;
    const deviceType = document.getElementById('device-type').value;
    const patientId = localStorage.getItem('patientId');
    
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
                patient_id: parseInt(patientId),
                device_id: deviceId,
                device_type: deviceType
            })
        });
        
        if (response.ok) {
            alert('Device connected successfully!');
            document.getElementById('device-id').value = '';
            loadRealtimeMetrics(patientId);
        } else {
            alert('Failed to connect device');
        }
    } catch (error) {
        console.error('Error connecting device:', error);
        alert('Error connecting device');
    }
}

// ==================== HEALTH METRICS ====================
async function loadHealthMetrics() {
    const patientId = localStorage.getItem('patientId');
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/health-metrics/${patientId}?limit=50`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const metrics = await response.json();
            
            const tbody = document.getElementById('metrics-body');
            tbody.innerHTML = metrics.map(m => `
                <tr>
                    <td>${new Date(m.timestamp).toLocaleString()}</td>
                    <td>${m.heart_rate || '--'} bpm</td>
                    <td>${m.spo2 || '--'}%</td>
                    <td>${m.temperature ? m.temperature.toFixed(1) : '--'}°C</td>
                    <td>
                        ${m.heart_rate > 120 || m.spo2 < 90 ? '⚠️ Alert' : '✓ Normal'}
                    </td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading metrics:', error);
    }
}

// ==================== QUESTIONNAIRE ====================
async function submitQuestionnaire(event) {
    event.preventDefault();
    const patientId = localStorage.getItem('patientId');
    
    const data = {
        patient_id: parseInt(patientId),
        lifestyle_food: document.getElementById('food-input').value,
        unusual_symptoms: document.getElementById('symptoms-input').value,
        diet: document.getElementById('diet-input').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/daily-questionnaire`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            alert('Daily report submitted successfully!');
            event.target.reset();
            loadHealthScore(patientId);
        }
    } catch (error) {
        console.error('Error submitting questionnaire:', error);
        alert('Error submitting report');
    }
}

// ==================== PREDICTIONS ====================
async function loadPredictions() {
    const patientId = localStorage.getItem('patientId');
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/predictions/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const predictions = await response.json();
            
            const container = document.getElementById('predictions-container');
            if (predictions.length === 0) {
                container.innerHTML = '<p>No predictions available yet. Keep monitoring your health.</p>';
            } else {
                container.innerHTML = predictions.map(p => `
                    <div class="card" style="border-left: 4px solid ${p.severity === 'critical' ? '#ef4444' : p.severity === 'high' ? '#f59e0b' : '#10b981'};">
                        <h4>${p.disease_name}</h4>
                        <p>Risk: <strong>${p.risk_percentage}%</strong></p>
                        <p>Severity: <strong>${p.severity.toUpperCase()}</strong></p>
                        ${p.details ? `<p>${p.details}</p>` : ''}
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading predictions:', error);
    }
}

// ==================== HOSPITALS ====================
async function searchHospitals() {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/all`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const hospitals = await response.json();
            
            const container = document.getElementById('hospitals-container');
            container.innerHTML = hospitals.map(h => `
                <div class="card">
                    <h4>${h.hospital_name}</h4>
                    <p><strong>Address:</strong> ${h.address}</p>
                    <p><strong>City:</strong> ${h.city}</p>
                    <p><strong>Phone:</strong> ${h.phone}</p>
                    <p><strong>Available Beds:</strong> ${h.available_beds || 0} total, ${h.icu_beds || 0} ICU</p>
                    <p><strong>Doctors Available:</strong> ${h.doctor_count || 0}</p>
                    <button class="btn-primary" onclick="bookHospitalAppointment(${h.id})">Book Appointment</button>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading hospitals:', error);
    }
}

function bookHospitalAppointment(hospitalId) {
    showSection('appointments');
    const hospitalSelect = document.getElementById('hospital-select');
    if (hospitalSelect) {
        hospitalSelect.value = String(hospitalId);
        loadDoctorsForHospital(hospitalId);
    }
}

// ==================== PRESCRIPTIONS ====================
async function loadPrescriptions() {
    const patientId = localStorage.getItem('patientId');
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/prescriptions/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const prescriptions = await response.json();
            
            const container = document.getElementById('prescriptions-container');
            if (prescriptions.length === 0) {
                container.innerHTML = '<p>No active prescriptions</p>';
            } else {
                container.innerHTML = prescriptions.map(p => `
                    <div class="card">
                        <h4>${p.medicine_name}</h4>
                        <p><strong>Dosage:</strong> ${p.dosage}</p>
                        <p><strong>Frequency:</strong> ${p.frequency}</p>
                        <p><strong>Duration:</strong> ${p.duration}</p>
                        <p>${p.description}</p>
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading prescriptions:', error);
    }
}

// ==================== PHARMACY ====================
async function searchMedicines() {
    const query = document.getElementById('medicine-search').value;
    
    if (!query) {
        alert('Please enter medicine name');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/pharmacy/medicines/search/${query}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const medicines = await response.json();
            
            const container = document.getElementById('medicines-container');
            if (medicines.length === 0) {
                container.innerHTML = '<p>No medicines found</p>';
            } else {
                container.innerHTML = medicines.map(m => `
                    <div class="card">
                        <h4>${m.medicine_name} (${m.dosage})</h4>
                        <p><strong>Pharmacy:</strong> ${m.pharmacy_name}</p>
                        <p><strong>Price:</strong> ₹${m.price}</p>
                        <p><strong>Available:</strong> ${m.quantity} units</p>
                        <p><strong>Location:</strong> ${m.address}</p>
                        <button class="btn-primary" onclick="buyMedicine(${m.id})">Buy Now</button>
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error searching medicines:', error);
    }
}

// ==================== BLOOD BANK ====================
async function requestBlood() {
    const patientId = localStorage.getItem('patientId');
    const bloodType = document.getElementById('blood-type').value;
    const units = parseInt(document.getElementById('blood-units').value);
    const urgency = document.getElementById('blood-urgency').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/pharmacy/blood-request`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: parseInt(patientId),
                blood_type: bloodType,
                units_needed: units,
                urgency: urgency
            })
        });
        
        if (response.ok) {
            alert('Blood request created successfully!');
            loadBloodAvailability();
        }
    } catch (error) {
        console.error('Error requesting blood:', error);
        alert('Error requesting blood');
    }
}

async function loadBloodAvailability() {
    try {
        const selectedBloodType = document.getElementById('blood-type')?.value || 'O+';
        const response = await fetch(`${API_BASE_URL}/pharmacy/blood/search/${encodeURIComponent(selectedBloodType)}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const blood = await response.json();
            
            const container = document.getElementById('blood-availability');
            if (blood.length === 0) {
                container.innerHTML = `<p>No ${selectedBloodType} blood available currently</p>`;
            } else {
                container.innerHTML = blood.map(b => `
                    <div class="card">
                        <p><strong>Pharmacy:</strong> ${b.pharmacy_name}</p>
                        <p><strong>Blood Type:</strong> ${b.blood_type}</p>
                        <p><strong>Available Units:</strong> ${b.units_available}</p>
                        <p><strong>Phone:</strong> ${b.phone}</p>
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading blood availability:', error);
    }
}

// ==================== DOCTOR AI CHAT ====================
let doctorChatHistoryLoaded = false;

function addChatMessage(role, text) {
    const container = document.getElementById('chat-messages');
    const message = document.createElement('div');
    message.className = `chat-message ${role}`;
    message.textContent = text;
    container.appendChild(message);
    container.scrollTop = container.scrollHeight;
}

async function loadDoctorChatHistory() {
    if (doctorChatHistoryLoaded) return;
    const patientId = localStorage.getItem('patientId');
    const status = document.getElementById('chat-status');

    try {
        const response = await fetch(`${API_BASE_URL}/chatbot/history/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });

        if (!response.ok) return;

        const history = await response.json();
        if (history.length > 0) {
            const container = document.getElementById('chat-messages');
            container.innerHTML = '';
            history.forEach(item => addChatMessage(item.role, item.message));
        }
        doctorChatHistoryLoaded = true;
        status.textContent = history.length ? 'Previous Doctor AI conversation loaded.' : '';
    } catch (error) {
        console.error('Error loading Doctor AI history:', error);
    }
}

async function sendDoctorChat(event) {
    event.preventDefault();
    const input = document.getElementById('chat-input');
    const status = document.getElementById('chat-status');
    const message = input.value.trim();
    const patientId = localStorage.getItem('patientId');

    if (!message) return;

    addChatMessage('user', message);
    input.value = '';
    status.textContent = 'Doctor AI is reviewing your profile and latest vitals...';

    try {
        const response = await fetch(`${API_BASE_URL}/chatbot/doctor`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: parseInt(patientId),
                message
            })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || 'Doctor AI request failed');
        }

        addChatMessage('assistant', data.reply);
        if (data.source === 'openai') {
            status.textContent = 'Answered using OpenAI with your saved daily routine, symptoms, vitals, and medical history.';
        } else if (data.source === 'gemini') {
            status.textContent = 'Answered using Gemini with your saved daily routine, symptoms, vitals, and medical history.';
        } else {
            status.textContent = 'Answered using local medical safety guidance. Check OPENAI_API_KEY or GEMINI_API_KEY in backend .env.';
        }
    } catch (error) {
        console.error('Doctor AI error:', error);
        addChatMessage('assistant', 'I could not reach the AI service right now. If symptoms are severe, contact emergency care. Otherwise, try again in a moment.');
        status.textContent = 'Doctor AI unavailable.';
    }
}

// ==================== FAMILY MEMBERS ====================
async function addFamilyMember() {
    const patientId = localStorage.getItem('patientId');
    const name = document.getElementById('member-name').value;
    const relationship = document.getElementById('member-relationship').value;
    const phone = document.getElementById('member-phone').value;
    const email = document.getElementById('member-email').value;
    
    if (!name) {
        alert('Please enter name');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/family-members`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: parseInt(patientId),
                name, relationship, phone, email
            })
        });
        
        if (response.ok) {
            alert('Family member added!');
            document.getElementById('member-name').value = '';
            document.getElementById('member-relationship').value = '';
            document.getElementById('member-phone').value = '';
            document.getElementById('member-email').value = '';
            loadFamilyMembers();
        }
    } catch (error) {
        console.error('Error adding family member:', error);
    }
}

async function loadFamilyMembers() {
    const patientId = localStorage.getItem('patientId');
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/family-members/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const members = await response.json();
            
            const container = document.getElementById('family-members');
            if (members.length === 0) {
                container.innerHTML = '<p>No family members added</p>';
            } else {
                container.innerHTML = members.map(m => `
                    <div class="card">
                        <p><strong>${m.name}</strong> (${m.relationship})</p>
                        <p>Phone: ${m.phone}</p>
                        <p>Email: ${m.email}</p>
                        <button class="btn-secondary" onclick="removeFamilyMember(${m.id})">Remove</button>
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading family members:', error);
    }
}

async function removeFamilyMember(memberId) {
    if (!confirm('Remove this family member?')) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/family-members/${memberId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            loadFamilyMembers();
        }
    } catch (error) {
        console.error('Error removing family member:', error);
    }
}

// ==================== PROFILE ====================
async function updateProfile(event) {
    event.preventDefault();
    const patientId = localStorage.getItem('patientId');
    
    const data = {
        first_name: document.getElementById('first-name').value,
        last_name: document.getElementById('last-name').value,
        age: parseInt(document.getElementById('age').value),
        gender: document.getElementById('gender').value,
        medical_history: document.getElementById('medical-history').value,
        allergies: document.getElementById('allergies').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/patient/profile/${patientId}`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            alert('Profile updated successfully!');
        }
    } catch (error) {
        console.error('Error updating profile:', error);
    }
}

// ==================== APPOINTMENTS ====================
async function loadAppointments() {
    const patientId = localStorage.getItem('patientId');
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/appointments/${patientId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const appointments = await response.json();
            
            const container = document.getElementById('appointments-container');
            if (appointments.length === 0) {
                container.innerHTML = '<p>No appointments scheduled</p>';
            } else {
                container.innerHTML = appointments.map(a => `
                    <div class="card" style="border-left: 4px solid #2563eb; margin-bottom: 10px;">
                        <div style="display: flex; justify-content: space-between; align-items: start;">
                            <div>
                                <p><strong>${a.doctor_name}</strong> (${a.specialization})</p>
                                <p>📍 ${a.hospital_name}</p>
                                <p>📅 ${new Date(a.appointment_date).toLocaleString()}</p>
                                <p>📞 ${a.phone}</p>
                                <p>Status: <span class="status-badge ${a.status}">${a.status}</span></p>
                                ${a.notes ? `<p>Notes: ${a.notes}</p>` : ''}
                            </div>
                            <button class="btn-secondary" onclick="cancelAppointment(${a.id})">Cancel</button>
                        </div>
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading appointments:', error);
    }
}

async function loadHospitalsForBooking() {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/all`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const hospitals = await response.json();
            
            const select = document.getElementById('hospital-select');
            select.innerHTML = '<option value="">-- Select Hospital --</option>' +
                hospitals.map(h => `<option value="${h.id}">${h.hospital_name} - ${h.address}</option>`).join('');
        }
    } catch (error) {
        console.error('Error loading hospitals:', error);
    }
}

async function loadDoctorsForHospital(hospitalId) {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/doctors/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const doctors = await response.json();
            
            const select = document.getElementById('doctor-select');
            select.innerHTML = '<option value="">-- Select Doctor --</option>' +
                doctors.map(d => `<option value="${d.id}">${d.name} - ${d.specialization} (₹${d.consultation_fee})</option>`).join('');
        }
    } catch (error) {
        console.error('Error loading doctors:', error);
    }
}

async function bookAppointment(event) {
    event.preventDefault();
    
    const patientId = localStorage.getItem('patientId');
    const appointmentDate = document.getElementById('appointment-date').value;
    const doctorId = document.getElementById('doctor-select').value;
    const hospitalId = document.getElementById('hospital-select').value;
    const notes = document.getElementById('appointment-notes').value;
    const ambulanceRequested = document.getElementById('ambulance-check').checked;
    
    if (!doctorId || !hospitalId || !appointmentDate) {
        alert('Please fill in all required fields');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/appointments`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: parseInt(patientId),
                doctor_id: parseInt(doctorId),
                hospital_id: parseInt(hospitalId),
                appointment_date: new Date(appointmentDate).toISOString(),
                notes: notes,
                ambulance_requested: ambulanceRequested
            })
        });
        
        if (response.ok) {
            alert('Appointment booked successfully!');
            document.getElementById('appointment-notes').value = '';
            document.getElementById('appointment-date').value = '';
            document.getElementById('doctor-select').value = '';
            document.getElementById('hospital-select').value = '';
            document.getElementById('ambulance-check').checked = false;
            loadAppointments();
        } else {
            const error = await response.json();
            alert('Error booking appointment: ' + error.detail);
        }
    } catch (error) {
        console.error('Error booking appointment:', error);
        alert('Error booking appointment');
    }
}

async function cancelAppointment(appointmentId) {
    if (!confirm('Cancel this appointment?')) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/appointments/${appointmentId}`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ status: 'cancelled' })
        });
        
        if (response.ok) {
            alert('Appointment cancelled');
            loadAppointments();
        }
    } catch (error) {
        console.error('Error cancelling appointment:', error);
    }
}

// Load appointments when switching to appointments section
document.addEventListener('DOMContentLoaded', () => {
    const originalShowSection = window.showSection;
    window.showSection = function(sectionId) {
        originalShowSection(sectionId);
        
        if (sectionId === 'appointments') {
            loadAppointments();
            loadHospitalsForBooking();
            
            // Setup event listener for hospital selection
            setTimeout(() => {
                const hospitalSelect = document.getElementById('hospital-select');
                if (hospitalSelect) {
                    hospitalSelect.addEventListener('change', (e) => {
                        if (e.target.value) {
                            loadDoctorsForHospital(e.target.value);
                        }
                    });
                }
            }, 500);
        }
    };
});

// Load doctors when hospital is selected
document.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
        const hospitalSelect = document.getElementById('hospital-select');
        if (hospitalSelect) {
            hospitalSelect.addEventListener('change', (e) => {
                if (e.target.value) {
                    loadDoctorsForHospital(e.target.value);
                }
            });
        }
    }, 1000);
});

// ==================== NOTIFICATIONS ====================
function showNotifications() {
    document.getElementById('notification-modal').style.display = 'block';
    loadAlerts(localStorage.getItem('patientId'));
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// ==================== REAL-TIME UPDATES ====================
function startRealTimeUpdates() {
    const patientId = localStorage.getItem('patientId');
    
    // Update metrics every 30 seconds
    setInterval(() => {
        loadRealtimeMetrics(patientId);
        loadAlerts(patientId);
    }, 30000);
}

// Close modal when clicking outside
window.onclick = (event) => {
    const modal = document.getElementById('notification-modal');
    if (event.target == modal) {
        modal.style.display = 'none';
    }
}

// Load data when switching to section
document.addEventListener('show-section', (e) => {
    const sectionId = e.detail;
    
    switch(sectionId) {
        case 'health-data':
            loadHealthMetrics();
            break;
        case 'predictions':
            loadPredictions();
            break;
        case 'prescriptions':
            loadPrescriptions();
            break;
        case 'hospitals':
            searchHospitals();
            break;
        case 'blood-bank':
            loadBloodAvailability();
            break;
        case 'family':
            loadFamilyMembers();
            break;
    }
});
