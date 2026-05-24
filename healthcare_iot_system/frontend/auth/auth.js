const API_BASE_URL = 'http://localhost:8000/api';

async function loginDemo(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    
    if (!email || !password) {
        alert('Please enter email and password');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: email,
                password: password
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Store token and user info
            localStorage.setItem('authToken', data.access_token);
            localStorage.setItem('userId', data.user_id);
            localStorage.setItem('userType', data.user_type);
            localStorage.setItem('email', email);
            
            // If patient, store patient ID
            if (data.patient_id) {
                localStorage.setItem('patientId', data.patient_id);
            }
            if (data.hospital_id) {
                localStorage.setItem('hospitalId', data.hospital_id);
            }
            
            // Redirect to interface selection
            window.location.href = '/interface';
        } else {
            const error = await response.json();
            alert('Login failed: ' + (error.detail || 'Invalid credentials'));
        }
    } catch (error) {
        console.error('Login error:', error);
        alert('Login error: ' + error.message);
    }
}
