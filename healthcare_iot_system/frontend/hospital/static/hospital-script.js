// ==================== CONFIGURATION ====================
const API_BASE_URL = 'http://localhost:8000/api';
let currentHospital = null;
let authToken = localStorage.getItem('authToken');

// ==================== INITIALIZATION ====================
document.addEventListener('DOMContentLoaded', async () => {
    if (!authToken) {
        window.location.href = '/login';
        return;
    }
    
    initializeDashboard();
    await loadHospitalData();
    loadDashboardMetrics();
    startRealTimeUpdates();
});

function initializeDashboard() {
    showSection('dashboard');
}

// ==================== AUTHENTICATION ====================
function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('hospitalId');
    localStorage.removeItem('selectedInterface');
    window.location.href = '/login';
}

// ==================== HOSPITAL DATA ====================
async function loadHospitalData() {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/my`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const data = await response.json();
            if (data.hospital_name) {
                currentHospital = data;
                localStorage.setItem('hospitalId', data.id);
            } else {
                currentHospital = {
                    hospital_name: '',
                    address: '',
                    city: '',
                    state: '',
                    phone: '',
                    email: localStorage.getItem('email') || '',
                    website: '',
                    ambulance_available: true,
                };
            }
            document.getElementById('hospital-name').textContent = currentHospital.hospital_name;
            updateHospitalInfoForm();
        }
    } catch (error) {
        console.error('Error loading hospital data:', error);
    }
}

function updateHospitalInfoForm() {
    if (!currentHospital) return;
    
    document.getElementById('hosp-name').value = currentHospital.hospital_name || '';
    document.getElementById('hosp-address').value = currentHospital.address || '';
    document.getElementById('hosp-city').value = currentHospital.city || '';
    document.getElementById('hosp-state').value = currentHospital.state || '';
    document.getElementById('hosp-phone').value = currentHospital.phone || '';
    document.getElementById('hosp-email').value = currentHospital.email || '';
    document.getElementById('hosp-website').value = currentHospital.website || '';
    document.getElementById('ambulance-available').checked = currentHospital.ambulance_available;
}

async function updateHospitalInfo(event) {
    event.preventDefault();
    
    const data = {
        hospital_name: document.getElementById('hosp-name').value,
        address: document.getElementById('hosp-address').value,
        city: document.getElementById('hosp-city').value,
        state: document.getElementById('hosp-state').value,
        phone: document.getElementById('hosp-phone').value,
        email: document.getElementById('hosp-email').value,
        website: document.getElementById('hosp-website').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/my`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            const result = await response.json();
            localStorage.setItem('hospitalId', result.hospital_id);
            document.getElementById('hospital-name').textContent = data.hospital_name;
            alert('Hospital details saved to this email account.');
            loadHospitalData();
        } else {
            alert('Failed to save hospital details');
        }
    } catch (error) {
        console.error('Error updating hospital info:', error);
        alert('Error saving hospital details');
    }
}

// ==================== SECTION NAVIGATION ====================
function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    document.querySelectorAll('.nav-menu a').forEach(link => {
        link.classList.remove('active');
    });
    
    document.getElementById(sectionId).classList.add('active');
    document.querySelector(`a[href="#${sectionId}"]`)?.classList.add('active');
    
    const titles = {
        'dashboard': 'Hospital Dashboard',
        'hospital-info': 'Hospital Information',
        'beds': 'Bed Management',
        'doctors': 'Doctors',
        'appointments': 'Appointments',
        'patients': 'Patient Records',
        'emergency': 'Emergency Management',
        'reports': 'Reports'
    };
    
    document.getElementById('section-title').textContent = titles[sectionId] || 'Dashboard';

    if (sectionId === 'beds') loadBedStatusTable();
    if (sectionId === 'doctors') loadDoctorsList();
    if (sectionId === 'appointments') loadAppointmentsList();
    if (sectionId === 'patients') loadPatientRecords();
    if (sectionId === 'emergency') loadEmergenciesList();
}

// ==================== DASHBOARD ====================
async function loadDashboardMetrics() {
    try {
        const hospitalId = localStorage.getItem('hospitalId');
        if (!hospitalId) {
            document.getElementById('available-beds').textContent = '0';
            document.getElementById('icu-beds').textContent = '0';
            document.getElementById('today-appointments').textContent = '0';
            document.getElementById('total-doctors').textContent = '0';
            return;
        }

        const response = await fetch(`${API_BASE_URL}/hospital/dashboard/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('available-beds').textContent = data.available_beds;
            document.getElementById('icu-beds').textContent = data.icu_beds;
            document.getElementById('today-appointments').textContent = data.today_appointments;
            document.getElementById('total-doctors').textContent = data.total_doctors;
            document.getElementById('emergency-count').textContent = data.active_emergencies;
        }

        await loadBedStatus(hospitalId);
    } catch (error) {
        console.error('Error loading dashboard metrics:', error);
    }
}

async function loadBedStatus(hospitalId) {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/beds/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const beds = await response.json();
            
            let totalAvailable = 0;
            let icuAvailable = 0;
            
            beds.forEach(bed => {
                totalAvailable += bed.available_beds;
                if (bed.bed_type === 'icu') {
                    icuAvailable = bed.available_beds;
                }
            });
            
            document.getElementById('available-beds').textContent = totalAvailable;
            document.getElementById('icu-beds').textContent = icuAvailable;
            
            // Update bed occupancy chart
            updateBedOccupancyChart(beds);
        }
    } catch (error) {
        console.error('Error loading bed status:', error);
    }
}

function updateBedOccupancyChart(beds) {
    const ctx = document.getElementById('bedOccupancyChart').getContext('2d');
    
    const labels = beds.map(b => {
        const bedTypeMap = {
            'general': 'General',
            'semi_special': 'Semi-Special',
            'special': 'Special',
            'icu': 'ICU'
        };
        return bedTypeMap[b.bed_type] || b.bed_type;
    });
    
    const occupiedData = beds.map(b => b.total_beds - b.available_beds);
    const availableData = beds.map(b => b.available_beds);
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Occupied',
                    data: occupiedData,
                    backgroundColor: '#dc2626'
                },
                {
                    label: 'Available',
                    data: availableData,
                    backgroundColor: '#10b981'
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                x: { stacked: true },
                y: { stacked: true }
            }
        }
    });
}

async function loadAppointmentsCount(hospitalId) {
    const response = await fetch(`${API_BASE_URL}/hospital/dashboard/${hospitalId}`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
    });
    if (response.ok) {
        const data = await response.json();
        document.getElementById('today-appointments').textContent = data.today_appointments;
    }
}

async function loadDoctorsCount(hospitalId) {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/doctors/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const doctors = await response.json();
            document.getElementById('total-doctors').textContent = doctors.length;
        }
    } catch (error) {
        console.error('Error loading doctors count:', error);
    }
}

async function loadEmergencies(hospitalId) {
    const response = await fetch(`${API_BASE_URL}/hospital/emergency/hospital/${hospitalId}`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
    });
    if (response.ok) {
        const emergencies = await response.json();
        document.getElementById('emergency-count').textContent = emergencies.filter(e => e.status === 'active').length;
    }
}

// ==================== BED MANAGEMENT ====================
async function updateBedType(bedType) {
    const hospitalId = localStorage.getItem('hospitalId');
    if (!hospitalId) {
        alert('Save hospital information first.');
        showSection('hospital-info');
        return;
    }
    
    const totalField = `${bedType}-total`;
    const availableField = `${bedType}-available`;
    const priceField = `${bedType}-price`;
    
    const total = parseInt(document.getElementById(totalField).value);
    const available = parseInt(document.getElementById(availableField).value);
    const price = parseFloat(document.getElementById(priceField).value);
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/beds`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                hospital_id: parseInt(hospitalId),
                bed_type: bedType,
                total_beds: total,
                available_beds: available,
                price_per_day: price
            })
        });
        
        if (response.ok) {
            alert(`${bedType} beds updated successfully!`);
            loadBedStatus(hospitalId);
        }
    } catch (error) {
        console.error('Error updating bed type:', error);
        alert('Error updating beds');
    }
}

async function loadBedStatusTable() {
    const hospitalId = localStorage.getItem('hospitalId');
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/beds/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const beds = await response.json();
            
            const tbody = document.getElementById('bed-status-body');
            tbody.innerHTML = beds.map(bed => {
                const occupancy = ((bed.total_beds - bed.available_beds) / bed.total_beds * 100).toFixed(0);
                const bedTypeMap = {
                    'general': 'General',
                    'semi_special': 'Semi-Special',
                    'special': 'Special',
                    'icu': 'ICU'
                };
                
                return `
                    <tr>
                        <td>${bedTypeMap[bed.bed_type]}</td>
                        <td>${bed.total_beds}</td>
                        <td>${bed.available_beds}</td>
                        <td>${bed.total_beds - bed.available_beds}</td>
                        <td>${occupancy}%</td>
                        <td>₹${bed.price_per_day}/day</td>
                    </tr>
                `;
            }).join('');
        }
    } catch (error) {
        console.error('Error loading bed status table:', error);
    }
}

// ==================== DOCTORS ====================
async function addDoctor(event) {
    event.preventDefault();
    const hospitalId = localStorage.getItem('hospitalId');
    if (!hospitalId) {
        alert('Save hospital information first.');
        showSection('hospital-info');
        return;
    }
    
    const data = {
        hospital_id: parseInt(hospitalId),
        name: document.getElementById('doctor-name').value,
        specialization: document.getElementById('doctor-specialization').value,
        phone: document.getElementById('doctor-phone').value,
        email: document.getElementById('doctor-email').value,
        consultation_fee: parseFloat(document.getElementById('doctor-consultation').value || 0),
        treatment_fee: parseFloat(document.getElementById('doctor-treatment').value || 0),
        operation_fee: parseFloat(document.getElementById('doctor-operation').value || 0)
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/doctors`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            alert('Doctor added successfully!');
            event.target.reset();
            loadDoctorsList();
        }
    } catch (error) {
        console.error('Error adding doctor:', error);
        alert('Error adding doctor');
    }
}

async function loadDoctorsList() {
    const hospitalId = localStorage.getItem('hospitalId');
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/doctors/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        
        if (response.ok) {
            const doctors = await response.json();
            
            const container = document.getElementById('doctors-list');
            if (doctors.length === 0) {
                container.innerHTML = '<p>No doctors added yet</p>';
            } else {
                container.innerHTML = doctors.map(doc => `
                    <div class="card" style="margin-bottom: 15px;">
                        <h4>${doc.name}</h4>
                        <p><strong>Specialization:</strong> ${doc.specialization}</p>
                        <p><strong>Contact:</strong> ${doc.phone} | ${doc.email}</p>
                        <p><strong>Fees:</strong> Consultation: ₹${doc.consultation_fee} | Treatment: ₹${doc.treatment_fee} | Operation: ₹${doc.operation_fee}</p>
                        <p>Status: ${doc.is_available ? '✓ Available' : '✗ Unavailable'}</p>
                    </div>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading doctors list:', error);
    }
}

// ==================== APPOINTMENTS ====================
async function loadAppointmentsList() {
    const hospitalId = localStorage.getItem('hospitalId');
    const tbody = document.getElementById('appointments-body');
    if (!hospitalId) {
        tbody.innerHTML = '<tr><td colspan="6">Save hospital information first</td></tr>';
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/hospital/appointments/hospital/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (!response.ok) throw new Error('Failed to load appointments');
        const appointments = await response.json();
        if (appointments.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6">No appointments yet</td></tr>';
            return;
        }
        tbody.innerHTML = appointments.map(a => `
            <tr>
                <td>${new Date(a.appointment_date).toLocaleString()}</td>
                <td>${a.first_name} ${a.last_name}</td>
                <td>${a.doctor_name}</td>
                <td>
                    <select class="status-select" onchange="updateAppointmentStatus(${a.id}, this.value)">
                        <option value="scheduled" ${a.status === 'scheduled' ? 'selected' : ''}>Scheduled</option>
                        <option value="completed" ${a.status === 'completed' ? 'selected' : ''}>Completed</option>
                        <option value="cancelled" ${a.status === 'cancelled' ? 'selected' : ''}>Cancelled</option>
                        <option value="no_show" ${a.status === 'no_show' ? 'selected' : ''}>No Show</option>
                    </select>
                </td>
                <td>${a.ambulance_requested ? '✓ Yes' : 'No'}</td>
                <td>
                    <button class="btn-small" onclick="viewAppointmentDetails(${a.id})">Details</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading appointments:', error);
        tbody.innerHTML = '<tr><td colspan="6">Could not load appointments</td></tr>';
    }
}

async function updateAppointmentStatus(appointmentId, newStatus) {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/appointments/${appointmentId}`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ status: newStatus })
        });
        
        if (response.ok) {
            loadAppointmentsList();
        } else {
            alert('Failed to update appointment status');
        }
    } catch (error) {
        console.error('Error updating appointment:', error);
        alert('Error updating appointment');
    }
}

function viewAppointmentDetails(appointmentId) {
    alert('Appointment ID: ' + appointmentId + '\nDetailed view can be connected next');
}

async function loadPatientRecords() {
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/patients`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (!response.ok) throw new Error('Failed to load patients');

        const patients = await response.json();
        renderPatients(patients);
    } catch (error) {
        console.error('Error loading patients:', error);
        document.getElementById('patient-records').innerHTML = '<p>Could not load patient records</p>';
    }
}

function renderPatients(patients) {
    const container = document.getElementById('patient-records');
    if (!patients.length) {
        container.innerHTML = '<p>No patient records yet</p>';
        return;
    }

    container.innerHTML = patients.map(p => `
        <div class="card" style="margin-bottom: 15px;">
            <h4>${p.first_name} ${p.last_name} <span style="font-size: 12px;">#${p.id}</span></h4>
            <p><strong>Age/Gender:</strong> ${p.age || '--'} / ${p.gender || '--'}</p>
            <p><strong>Phone:</strong> ${p.phone || '--'}</p>
            <p><strong>Latest Vitals:</strong> HR ${p.heart_rate || '--'} bpm, SpO2 ${p.spo2 || '--'}%, Temp ${p.temperature || '--'} C</p>
            <p><strong>History:</strong> ${p.medical_history || 'None'}</p>
        </div>
    `).join('');
}

async function searchPatients() {
    await loadPatientRecords();
    const query = document.getElementById('patient-search').value.toLowerCase();
    document.querySelectorAll('#patient-records .card').forEach(card => {
        card.style.display = card.textContent.toLowerCase().includes(query) ? '' : 'none';
    });
}

// ==================== EMERGENCY ====================
async function recordEmergency(event) {
    event.preventDefault();
    const hospitalId = localStorage.getItem('hospitalId');
    const patientId = parseInt(document.getElementById('emergency-patient-id').value);
    
    try {
        const response = await fetch(`${API_BASE_URL}/hospital/emergency/dispatch`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: patientId,
                hospital_id: parseInt(hospitalId),
                emergency_type: document.getElementById('emergency-type').value
            })
        });
        
        if (response.ok) {
            alert('Emergency recorded and family notified!');
            event.target.reset();
            loadEmergencies(hospitalId);
        }
    } catch (error) {
        console.error('Error recording emergency:', error);
        alert('Error recording emergency');
    }
}

async function loadEmergenciesList() {
    const hospitalId = localStorage.getItem('hospitalId');
    const container = document.getElementById('all-emergencies');
    if (!hospitalId) {
        container.innerHTML = '<p>Save hospital information first</p>';
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/hospital/emergency/hospital/${hospitalId}`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (!response.ok) throw new Error('Failed to load emergencies');
        const emergencies = await response.json();
        if (!emergencies.length) {
            container.innerHTML = '<p>No active emergencies</p>';
            return;
        }
        container.innerHTML = emergencies.map(e => `
            <div class="card" style="margin-bottom: 15px;">
                <h4>${e.emergency_type}</h4>
                <p>Patient: ${e.first_name} ${e.last_name} (#${e.patient_id})</p>
                <p>Status: ${e.status}</p>
                <p>Created: ${new Date(e.created_at).toLocaleString()}</p>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading emergencies:', error);
        container.innerHTML = '<p>Could not load emergencies</p>';
    }
}

function showEmergencies() {
    document.getElementById('emergency-modal').style.display = 'block';
    loadEmergenciesList();
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// ==================== REPORTS ====================
function generateOccupancyReport() {
    alert('Occupancy report generation coming soon!');
}

function generateRevenueReport() {
    alert('Revenue report generation coming soon!');
}

function generatePatientReport() {
    alert('Patient report generation coming soon!');
}

function generateEmergencyReport() {
    alert('Emergency report generation coming soon!');
}

// ==================== REAL-TIME UPDATES ====================
function startRealTimeUpdates() {
    const hospitalId = localStorage.getItem('hospitalId');
    
    // Update metrics every 60 seconds
    setInterval(() => {
        loadDashboardMetrics();
    }, 60000);
}

// Close modal when clicking outside
window.onclick = (event) => {
    const modal = document.getElementById('emergency-modal');
    if (event.target == modal) {
        modal.style.display = 'none';
    }
}
