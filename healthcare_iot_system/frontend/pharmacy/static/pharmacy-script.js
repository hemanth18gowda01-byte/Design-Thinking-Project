const API_BASE = 'http://localhost:8000/api';
let authToken = localStorage.getItem('authToken');

document.addEventListener('DOMContentLoaded', async () => {
    if (!authToken) {
        window.location.href = '/login';
        return;
    }

    await loadOrganizationData();
    loadDashboardData();
    loadMedicines();
    loadBloodInventory();
    loadOrders();
    loadRequests();
    loadSales();
});

function authHeaders() {
    return { 'Authorization': `Bearer ${authToken}` };
}

function jsonHeaders() {
    return { ...authHeaders(), 'Content-Type': 'application/json' };
}

function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('selectedInterface');
    localStorage.removeItem('pharmacyId');
    window.location.href = '/login';
}

function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(section => section.classList.remove('active'));
    document.querySelectorAll('.nav-menu a').forEach(link => link.classList.remove('active'));

    document.getElementById(sectionId).classList.add('active');
    const activeLink = document.querySelector(`a[href="#${sectionId}"]`);
    if (activeLink) {
        activeLink.classList.add('active');
        document.getElementById('section-title').textContent = activeLink.textContent.replace(/[^a-zA-Z\s]/g, '').trim();
    }

    if (sectionId === 'organization') loadOrganizationData();
    if (sectionId === 'medicines') loadMedicines();
    if (sectionId === 'blood-inventory') loadBloodInventory();
    if (sectionId === 'orders') loadOrders();
    if (sectionId === 'requests') loadRequests();
    if (sectionId === 'sales') loadSales();
}

async function loadOrganizationData() {
    try {
        const response = await fetch(`${API_BASE}/pharmacy/my`, { headers: authHeaders() });
        if (!response.ok) return;

        const data = await response.json();
        if (data.pharmacy_name) {
            localStorage.setItem('pharmacyId', data.id);
            document.getElementById('org-name').textContent = data.pharmacy_name;
            document.getElementById('org-name-input').value = data.pharmacy_name || '';
            document.getElementById('org-address').value = data.address || '';
            document.getElementById('org-city').value = data.city || '';
            document.getElementById('org-state').value = data.state || '';
            document.getElementById('org-phone').value = data.phone || '';
            document.getElementById('org-email').value = data.email || '';
            document.getElementById('org-website').value = data.website || '';
        } else {
            document.getElementById('org-email').value = localStorage.getItem('email') || '';
        }
    } catch (error) {
        console.error('Error loading organization:', error);
    }
}

async function updateOrgInfo(event) {
    event.preventDefault();

    const orgData = {
        pharmacy_name: document.getElementById('org-name-input').value,
        address: document.getElementById('org-address').value,
        city: document.getElementById('org-city').value,
        state: document.getElementById('org-state').value,
        phone: document.getElementById('org-phone').value,
        email: document.getElementById('org-email').value,
        website: document.getElementById('org-website').value
    };

    try {
        const response = await fetch(`${API_BASE}/pharmacy/my`, {
            method: 'PUT',
            headers: jsonHeaders(),
            body: JSON.stringify(orgData)
        });

        if (!response.ok) throw new Error('Failed to save organization');
        const result = await response.json();
        localStorage.setItem('pharmacyId', result.pharmacy_id);
        document.getElementById('org-name').textContent = orgData.pharmacy_name;
        alert('Organization saved to this email account');
        loadDashboardData();
    } catch (error) {
        console.error('Error saving organization:', error);
        alert('Failed to update organization');
    }
}

async function loadDashboardData() {
    try {
        const response = await fetch(`${API_BASE}/pharmacy/dashboard`, { headers: authHeaders() });
        if (!response.ok) {
            document.getElementById('total-medicines').textContent = '0';
            document.getElementById('low-stock').textContent = '0';
            document.getElementById('blood-units').textContent = '0';
            document.getElementById('today-sales').textContent = 'Rs 0';
            return;
        }

        const data = await response.json();
        document.getElementById('total-medicines').textContent = data.total_medicines || 0;
        document.getElementById('low-stock').textContent = data.low_stock_items || 0;
        document.getElementById('blood-units').textContent = data.total_blood_units || 0;
        document.getElementById('today-sales').textContent = `Rs ${data.today_sales || 0}`;
        document.getElementById('urgent-count').textContent = data.urgent_count || 0;

        if (data.stock_chart_data) createStockChart(data.stock_chart_data);
        if (data.sales_chart_data) createSalesChart(data.sales_chart_data);
        loadUrgentRequests();
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

async function loadMedicines() {
    const tbody = document.getElementById('medicines-body');
    try {
        const response = await fetch(`${API_BASE}/pharmacy/medicines`, { headers: authHeaders() });
        if (!response.ok) {
            tbody.innerHTML = '<tr><td colspan="7">Save organization information first</td></tr>';
            return;
        }

        const medicines = await response.json();
        if (medicines.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7">No medicines found</td></tr>';
            return;
        }

        tbody.innerHTML = medicines.map(med => `
            <tr>
                <td>${med.medicine_name}</td>
                <td>${med.dosage || '--'}</td>
                <td>${med.quantity}</td>
                <td>Rs ${med.price}</td>
                <td>${med.expiry_date || '--'}</td>
                <td><span class="status ${med.quantity > 20 ? 'in-stock' : 'low-stock'}">${med.quantity > 20 ? 'In Stock' : 'Low Stock'}</span></td>
                <td><button class="btn-small" onclick="alert('Quantity updates can be added next')">Update</button></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading medicines:', error);
        tbody.innerHTML = '<tr><td colspan="7">Could not load medicines</td></tr>';
    }
}

async function addMedicine(event) {
    event.preventDefault();
    const pharmacyId = localStorage.getItem('pharmacyId');
    if (!pharmacyId) {
        alert('Save organization information first.');
        showSection('organization');
        return;
    }

    const medicineData = {
        pharmacy_id: parseInt(pharmacyId),
        medicine_name: document.getElementById('medicine-name').value,
        generic_name: document.getElementById('medicine-category').value,
        dosage: document.getElementById('medicine-dosage').value,
        quantity: parseInt(document.getElementById('medicine-quantity').value),
        price: parseFloat(document.getElementById('medicine-price').value),
        manufacturer: document.getElementById('medicine-description').value,
        expiry_date: document.getElementById('medicine-expiry').value || null
    };

    try {
        const response = await fetch(`${API_BASE}/pharmacy/medicines`, {
            method: 'POST',
            headers: jsonHeaders(),
            body: JSON.stringify(medicineData)
        });

        if (!response.ok) throw new Error('Failed to add medicine');
        alert('Medicine added successfully');
        event.target.reset();
        loadMedicines();
        loadDashboardData();
    } catch (error) {
        console.error('Error adding medicine:', error);
        alert('Error adding medicine');
    }
}

async function loadBloodInventory() {
    try {
        const response = await fetch(`${API_BASE}/pharmacy/blood-inventory`, { headers: authHeaders() });
        if (!response.ok) {
            document.getElementById('blood-body').innerHTML = '<tr><td colspan="4">Save organization information first</td></tr>';
            return;
        }

        const bloodData = await response.json();
        Object.keys(bloodData).forEach(bloodType => {
            const inputId = `blood-${bloodType.toLowerCase().replace('+', '-plus').replace('-', '-minus')}`;
            const input = document.getElementById(inputId);
            if (input) input.value = bloodData[bloodType];
        });
        renderBloodTable(bloodData);
    } catch (error) {
        console.error('Error loading blood inventory:', error);
    }
}

async function updateBloodStock(bloodType) {
    if (!localStorage.getItem('pharmacyId')) {
        alert('Save organization information first.');
        showSection('organization');
        return;
    }

    const inputId = `blood-${bloodType.toLowerCase().replace('+', '-plus').replace('-', '-minus')}`;
    const units = parseInt(document.getElementById(inputId).value || 0);

    try {
        const response = await fetch(`${API_BASE}/pharmacy/blood-inventory/${encodeURIComponent(bloodType)}`, {
            method: 'PUT',
            headers: jsonHeaders(),
            body: JSON.stringify({ units })
        });

        if (!response.ok) throw new Error('Failed to update blood stock');
        alert(`${bloodType} blood stock updated`);
        loadBloodInventory();
        loadDashboardData();
    } catch (error) {
        console.error('Error updating blood:', error);
        alert('Failed to update blood stock');
    }
}

function renderBloodTable(bloodData) {
    const tbody = document.getElementById('blood-body');
    tbody.innerHTML = Object.entries(bloodData).map(([type, units]) => `
        <tr>
            <td>${type}</td>
            <td>${units}</td>
            <td>Current batch</td>
            <td><span class="status ${units > 10 ? 'in-stock' : 'low-stock'}">${units > 10 ? 'Available' : 'Low Stock'}</span></td>
        </tr>
    `).join('');
}

async function loadOrders() {
    const tbody = document.getElementById('orders-body');
    try {
        const response = await fetch(`${API_BASE}/pharmacy/orders`, { headers: authHeaders() });
        if (!response.ok) {
            tbody.innerHTML = '<tr><td colspan="7">Save organization information first</td></tr>';
            return;
        }

        const orders = await response.json();
        if (orders.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7">No orders</td></tr>';
            return;
        }

        tbody.innerHTML = orders.map(order => `
            <tr>
                <td>#${order.id}</td>
                <td>${order.customer_name}</td>
                <td>${order.items_count} items</td>
                <td>Rs ${order.amount}</td>
                <td>${new Date(order.created_at).toLocaleDateString()}</td>
                <td><span class="status ${order.status === 'delivered' ? 'completed' : 'pending'}">${order.status}</span></td>
                <td><button class="btn-small" onclick="alert('Order status update can be added next')">Update</button></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading orders:', error);
        tbody.innerHTML = '<tr><td colspan="7">Could not load orders</td></tr>';
    }
}

async function loadRequests() {
    try {
        const response = await fetch(`${API_BASE}/pharmacy/requests`, { headers: authHeaders() });
        if (!response.ok) throw new Error('Could not load requests');

        const requests = await response.json();
        loadEmergencyRequests(requests.emergency);
        loadMedicineRequests(requests.medicine);
        loadBloodRequests(requests.blood);
    } catch (error) {
        console.error('Error loading requests:', error);
    }
}

function loadEmergencyRequests(requests) {
    const container = document.getElementById('emergency-requests');
    container.innerHTML = !requests || requests.length === 0
        ? '<p>No emergency requests</p>'
        : requests.map(req => `<div class="request-card emergency"><h4>${req.type}</h4><p>Status: ${req.status}</p></div>`).join('');
}

function loadMedicineRequests(requests) {
    const container = document.getElementById('medicine-requests');
    container.innerHTML = !requests || requests.length === 0
        ? '<p>No medicine requests</p>'
        : requests.map(req => `<div class="request-card"><h4>${req.medicine_name}</h4><p>Status: ${req.status}</p></div>`).join('');
}

function loadBloodRequests(requests) {
    const container = document.getElementById('blood-requests');
    container.innerHTML = !requests || requests.length === 0
        ? '<p>No blood requests</p>'
        : requests.map(req => `
            <div class="request-card emergency">
                <h4>Blood Type: ${req.blood_type}</h4>
                <p>Units: ${req.units_needed}</p>
                <p>Patient: ${req.patient_name}</p>
                <p>Urgency: <strong>${req.urgency}</strong></p>
                <p>Status: <strong>${req.status}</strong></p>
            </div>
        `).join('');
}

async function loadUrgentRequests() {
    try {
        const response = await fetch(`${API_BASE}/pharmacy/urgent-requests`, { headers: authHeaders() });
        if (!response.ok) return;

        const requests = await response.json();
        const container = document.getElementById('urgent-requests-list');
        container.innerHTML = requests.length === 0
            ? '<p>No urgent requests</p>'
            : requests.map(req => `
                <div class="urgent-item">
                    <p><strong>${req.type}:</strong> ${req.description}</p>
                    <p>Requested at: ${new Date(req.created_at).toLocaleString()}</p>
                </div>
            `).join('');
    } catch (error) {
        console.error('Error loading urgent requests:', error);
    }
}

async function loadSales() {
    try {
        const response = await fetch(`${API_BASE}/pharmacy/sales`, { headers: authHeaders() });
        if (!response.ok) return;

        const salesData = await response.json();
        document.getElementById('today-sales-total').textContent = `Rs ${salesData.today_total || 0}`;
        document.getElementById('week-sales-total').textContent = `Rs ${salesData.week_total || 0}`;
        document.getElementById('month-sales-total').textContent = `Rs ${salesData.month_total || 0}`;
        document.getElementById('total-orders-count').textContent = salesData.total_orders || 0;
        loadTopMedicines(salesData.top_medicines);
    } catch (error) {
        console.error('Error loading sales:', error);
    }
}

function loadTopMedicines(medicines) {
    const tbody = document.getElementById('top-medicines-body');
    tbody.innerHTML = !medicines || medicines.length === 0
        ? '<tr><td colspan="3">No sales data</td></tr>'
        : medicines.map(med => `
            <tr>
                <td>${med.name}</td>
                <td>${med.units_sold}</td>
                <td>Rs ${med.revenue}</td>
            </tr>
        `).join('');
}

function searchMedicines() {
    const query = document.getElementById('medicine-search').value.toLowerCase();
    document.querySelectorAll('#medicines-body tr').forEach(row => {
        row.style.display = row.textContent.toLowerCase().includes(query) ? '' : 'none';
    });
}

function searchOrders() {
    const query = document.getElementById('order-search').value.toLowerCase();
    document.querySelectorAll('#orders-body tr').forEach(row => {
        row.style.display = row.textContent.toLowerCase().includes(query) ? '' : 'none';
    });
}

function showUrgentRequests() {
    loadUrgentRequests();
    document.getElementById('urgent-modal').style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

function generateInventoryReport() {
    document.getElementById('report-container').innerHTML = '<p>Inventory report uses current medicine and blood records.</p>';
}

function generateSalesReport() {
    document.getElementById('report-container').innerHTML = '<p>Sales report uses order records from this pharmacy account.</p>';
}

function generateBloodReport() {
    document.getElementById('report-container').innerHTML = '<p>Blood stock report uses the saved blood inventory.</p>';
}

function generateExpiredReport() {
    document.getElementById('report-container').innerHTML = '<p>Expired item reporting can be filtered from expiry dates.</p>';
}

let stockChart = null;
let salesChart = null;

function createStockChart(data) {
    const ctx = document.getElementById('stockChart').getContext('2d');
    if (stockChart) stockChart.destroy();
    stockChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['In Stock', 'Low Stock', 'Out of Stock'],
            datasets: [{
                data: [data.in_stock || 0, data.low_stock || 0, data.out_of_stock || 0],
                backgroundColor: ['#4CAF50', '#FFC107', '#F44336']
            }]
        }
    });
}

function createSalesChart(data) {
    const ctx = document.getElementById('salesChart').getContext('2d');
    if (salesChart) salesChart.destroy();
    salesChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.labels || [],
            datasets: [{
                label: 'Sales',
                data: data.values || [],
                borderColor: '#2196F3',
                backgroundColor: 'rgba(33, 150, 243, 0.1)',
                tension: 0.4
            }]
        }
    });
}

setInterval(() => {
    if (authToken) {
        loadDashboardData();
        loadOrders();
    }
}, 30000);
