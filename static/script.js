let isLogin = true;
const CLIENT_ID = "1095512144517-9b8929d613ia5osj94h8in5122j4phpt.apps.googleusercontent.com";

function toggleForm() {
    isLogin = !isLogin;
    document.getElementById('form-title').innerText = isLogin ? "Login" : "Sign Up";
    document.getElementById('submit-btn').innerText = isLogin ? "Login" : "Create Account";
}

window.onload = function () {
    google.accounts.id.initialize({
        client_id: CLIENT_ID,
        callback: handleCredentialResponse 
    });
    google.accounts.id.renderButton(
        document.getElementById("googleBtn"), 
        { theme: "outline", size: "large", width: "100%" }
    );
};

async function handleCredentialResponse(response) {
    const res = await fetch("http://127.0.0.1:8000/auth/google", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token: response.credential })
    });

    const data = await res.json();
    if (res.ok) {
        localStorage.setItem("token", data.access_token);
        alert("Google Login Successful!");
    } else {
        alert("Error: " + data.detail);
    }
}

document.getElementById('auth-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    if (isLogin) {
        // --- LOGIN MODE ---
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);

        const res = await fetch('http://127.0.0.1:8000/token', {
            method: 'POST',
            body: formData
        });

        const data = await res.json();
        if (res.ok) {
            localStorage.setItem('token', data.access_token);
            alert("Login Successful!");
        } else {
            alert(data.detail || "Login failed");
        }

    } else {
        // --- SIGN UP MODE ---
        const res = await fetch('http://127.0.0.1:8000/signup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password, email: username + "@example.com" })
        });

        const data = await res.json();
        if (res.ok) {
            alert("Account Created!");
            toggleForm();
        } else {
            alert(data.detail || "Signup failed");
        }
    }
});

async function requestReset() {
    const email = document.getElementById('reset-email').value;
    const res = await fetch("/forgot-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email })
    });
    alert("Check your email!");
}

function showForgotForm() {
    document.getElementById('forgot-modal').style.display = 'block';
}

function hideForgotForm() {
    document.getElementById('forgot-modal').style.display = 'none';
}

async function sendResetRequest() {
    const email = document.getElementById('forgot-email').value;
    
    const res = await fetch("http://127.0.0.1:8000/forgot-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email })
    });

    const data = await res.json();
    alert(data.message); 
    // In a real app, the link goes to their email. 
    // In our test, look at your Python Terminal for the link!
}

// This function runs when you click "Forgot Password"
function handleForgot() {
    const email = prompt("Enter your registered email:");
    if (!email) return;

    fetch("http://127.0.0.1:8000/forgot-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);
        // THIS LINE MAKES THE BOXES APPEAR
        document.getElementById('reset-section').style.display = 'block';
    });
}

// This function runs when you click the "Update Password" button
async function submitReset() {
    const token = document.getElementById('reset-token').value;
    const new_password = document.getElementById('new-password').value;

    const res = await fetch("http://127.0.0.1:8000/reset-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, new_password })
    });

    const data = await res.json();
    if (res.ok) {
        alert("Success! Password updated. You can now login.");
        document.getElementById('reset-section').style.display = 'none'; // Hide it again
    } else {
        alert("Error: " + data.detail);
    }
}