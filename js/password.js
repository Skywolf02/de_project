import { callApi } from './api.js'; 

document.addEventListener("DOMContentLoaded", () => {
    loadPasswords();
  
    document.getElementById("add-btn").addEventListener("click", addPassword);
    document.getElementById("biometric-btn").addEventListener("click", toggleBiometrics);
    document.getElementById("back-btn").addEventListener("click", goToDashboard);
});
  
async function loadPasswords() {
    const list = document.getElementById("passwordList");
    list.innerHTML = "";
  
    try {
        const response = await callApi('/password_manager/get');
        if (response.success) {
            const passwords = response.passwords;
            passwords.forEach((entry) => {
                const card = document.createElement("div");
                card.className = "password-card";
                card.innerHTML = `
                    <div class="info">
                        <p><strong>Website:</strong> ${entry.website}</p>
                        <p><strong>Username:</strong> ${entry.username}</p>
                        <p><strong>Password:</strong> 
                            <span id="pw-${entry.id}">••••••••</span> 
                            <span class="show" data-id="${entry.id}" data-password-hash="${entry.password_hash}">👁️</span>
                        </p>
                    </div>
                    <button class="delete" data-id="${entry.id}"></button>
                `;
                list.appendChild(card);
            });
        
            
            document.querySelectorAll(".show").forEach(btn => {
                btn.addEventListener("click", togglePassword);
            });
        
            document.querySelectorAll(".delete").forEach(btn => {
                btn.addEventListener("click", deletePassword);
            });
        } else {
            alert("Failed to load passwords: " + response.message);
        }
    } catch (error) {
        console.error("Error loading passwords:", error);
        alert("Error loading passwords. Please try again.");
    }
}
  
async function addPassword() {
    const website = document.getElementById("website").value;
    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;
  
    if (!website || !username || !password) {
        alert("Please fill in all fields.");
        return;
    }
  
    try {
        const response = await callApi('/password_manager/add', 'POST', { website, username, password });
        if (response.success) {
            alert("Password added successfully!");
            document.getElementById("website").value = "";
            document.getElementById("username").value = "";
            document.getElementById("password").value = "";
            loadPasswords(); 
        } else {
            alert("Failed to add password: " + response.message);
        }
    } catch (error) {
        console.error("Error adding password:", error);
        alert("Error adding password. Please try again.");
    }
}
  
async function deletePassword(event) {
    const passwordId = event.target.getAttribute("data-id");
    if (!confirm("Are you sure you want to delete this password?")) {
        return;
    }

    try {
        const response = await callApi(`/password_manager/delete/${passwordId}`, 'DELETE');
        if (response.success) {
            alert("Password deleted successfully!");
            loadPasswords(); 
        } else {
            alert("Failed to delete password: " + response.message);
        }
    } catch (error) {
        console.error("Error deleting password:", error);
        alert("Error deleting password. Please try again.");
    }
}
  
function togglePassword(event) {
    const passwordId = event.target.getAttribute("data-id");
    
    const span = document.getElementById(`pw-${passwordId}`);
  
    if (span.innerText === "••••••••") {
        span.innerText = "DecryptedPassword (Simulated)"; 
    } else {
        span.innerText = "••••••••";
    }
}
  
function toggleBiometrics() {
    const status = document.getElementById("biometricStatus");
    if (status.innerText === "Disabled") {
        status.innerText = "Enabled";
        alert("Biometrics Enabled (Simulated)");
    } else {
        status.innerText = "Disabled";
        alert("Biometrics Disabled (Simulated)");
    }
}
  
function goToDashboard() {
    window.location.href = "../html/dashboard.html";
}

