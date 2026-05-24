function requireDemoAuth() {
    if (!localStorage.getItem('authToken')) {
        window.location.href = '/login';
    }
}

async function loginDemo(event) {
    event.preventDefault();

    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value.trim();

    if (!email || !password) {
        alert('Enter email and password');
        return;
    }

    let loginResponse = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: email, password })
    });

    if (!loginResponse.ok) {
        const username = email.split('@')[0].replace(/[^a-zA-Z0-9_]/g, '_');
        const registerResponse = await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username,
                email,
                password,
                user_type: 'patient'
            })
        });

        if (!registerResponse.ok && registerResponse.status !== 400) {
            alert('Could not create account. Check backend terminal for details.');
            return;
        }

        loginResponse = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: email, password })
        });
    }

    if (!loginResponse.ok) {
        alert('Login failed. Check email/password.');
        return;
    }

    const loginData = await loginResponse.json();

    localStorage.setItem('authToken', loginData.access_token);
    localStorage.setItem('userId', loginData.user_id);
    localStorage.setItem('username', loginData.username);
    localStorage.setItem('email', loginData.email);

    window.location.href = '/interface';
}

function openInterface(role) {
    requireDemoAuth();
    localStorage.setItem('selectedInterface', role);

    const routes = {
        patient: '/patient-dashboard',
        hospital: '/hospital-dashboard',
        pharmacy: '/pharmacy-dashboard',
    };

    window.location.href = routes[role] || '/interface';
}

function logoutDemo() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('selectedInterface');
    window.location.href = '/login';
}

if (window.location.pathname === '/interface') {
    requireDemoAuth();
}
