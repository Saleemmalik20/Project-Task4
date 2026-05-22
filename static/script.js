const API = "http://127.0.0.1:5000";

async function register() {

    const username = document.getElementById("username").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const confirmPassword = document.getElementById("confirmPassword").value;

    const error = document.getElementById("error");

    error.innerText = "";

    if (!username || !email || !password || !confirmPassword) {
        error.innerText = "All fields are required";
        return;
    }

    if (password !== confirmPassword) {
        error.innerText = "Passwords do not match";
        return;
    }

    const response = await fetch(`${API}/register`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            username,
            email,
            password
        })
    });

    const data = await response.json();

    if (response.status === 201) {
        window.location.href = "login.html";
    } else {
        error.innerText = data.error;
    }
}


async function login() {

    const username = document.getElementById("loginUsername").value;
    const password = document.getElementById("loginPassword").value;

    const error = document.getElementById("loginError");

    error.innerText = "";

    const response = await fetch(`${API}/login`, {
        method: "POST",
        credentials: "include",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            username,
            password
        })
    });

    const data = await response.json();

    if (response.status === 200) {
        window.location.href = "dashboard.html";
    } else {
        error.innerText = data.error;
    }
}


async function loadDashboard() {

    const response = await fetch(`${API}/profile`, {
        method: "GET",
        credentials: "include"
    });

    if (response.status === 401) {
        window.location.href = "login.html";
        return;
    }

    const data = await response.json();

    document.getElementById("welcome").innerText =
        `Welcome, ${data.username}!`;

    document.getElementById("role").innerText =
        data.role;

    document.getElementById("created").innerText =
        data.created_at;
}


async function logout() {

    await fetch(`${API}/logout`, {
        method: "GET",
        credentials: "include"
    });

    window.location.href = "login.html";
}


if (window.location.pathname.includes("dashboard.html")) {
    loadDashboard();
}
