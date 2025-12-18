import { callApi } from './api.js'; 

document.addEventListener("DOMContentLoaded", () => {
  console.log(" dashboard.js loaded and DOM is ready");

  loadDashboardData();

  window.runScan = function () {
    
    const urlToScan = prompt("Enter URL to scan (e.g., https://example.com):");
    if (urlToScan) {
      alert(" Running a security scan...");
      callApi('/scanner/scan', 'POST', { url: urlToScan })
        .then(response => {
          console.log("Scan results:", response.results);
          addToLog(`Scan completed for ${urlToScan}. Vulnerabilities: ${response.results.vulnerabilities.length > 0 ? 'YES' : 'NO'}`);
          alert(`Scan completed! Check console for details. Vulnerabilities found: ${response.results.vulnerabilities.length}`);
        })
        .catch(error => {
          console.error("Scan failed:", error);
          addToLog(`Scan failed for ${urlToScan}.`);
          alert(`Scan failed: ${error.message}`);
        });
    }
  };

  window.addPassword = function () {
    console.log("Navigating to Password Manager...");
    window.location.href = "../html/password.html";
  };

  window.enableSandbox = function () {
    const codeToRun = prompt("Enter Python code to run in sandbox:");
    if (codeToRun) {
      alert("🧪 Running code in sandbox...");
      callApi('/sandbox/execute', 'POST', { code: codeToRun })
        .then(response => {
          console.log("Sandbox results:", response.results);
          addToLog(`Sandbox execution completed. Exit code: ${response.results.exit_code}`);
          alert(`Sandbox execution complete! Check console for output/errors.`);
        })
        .catch(error => {
          console.error("Sandbox failed:", error);
          addToLog(`Sandbox execution failed.`);
          alert(`Sandbox execution failed: ${error.message}`);
        });
    }
  };

  window.openChat = function () {
    console.log("Opening Chatbot...");
    window.location.href = "../html/chatbot.html";
  };

  function addToLog(message) {
    const logList = document.getElementById("log-list");
    if (logList) {
      const time = new Date().toLocaleTimeString();
      const li = document.createElement("li");
      li.textContent = `[${time}] ${message}`;
      logList.prepend(li);
    }
  }

  async function loadDashboardData() {
    try {
      const firewallStatusElem = document.getElementById("firewall-status");
      const passwordCountElem = document.getElementById("password-count");
      const leakStatusElem = document.getElementById("leak-status");

      const firewallResponse = await callApi('/firewall/status');
      if (firewallResponse.success !== false) { 
          firewallStatusElem.textContent = firewallResponse.status;
      } else {
          firewallStatusElem.textContent = "Error";
          console.error("Failed to load firewall status:", firewallResponse.message);
      }

      const passwordResponse = await callApi('/password_manager/get');
      if (passwordResponse.success !== false) {
          passwordCountElem.textContent = passwordResponse.passwords.length;
      } else {
          passwordCountElem.textContent = "Error";
          console.error("Failed to load password count:", passwordResponse.message);
      }

      const securityStatusResponse = await callApi('/security/status');
      if (securityStatusResponse.success !== false) {
          document.getElementById("last-scan").textContent = securityStatusResponse.details.last_full_scan ? new Date(securityStatusResponse.details.last_full_scan).toLocaleString() : "N/A";
          
          leakStatusElem.textContent = "Unknown"; 
      } else {
          console.error("Failed to load general security status:", securityStatusResponse.message);
      }

      addToLog("Dashboard data loaded.");

    } catch (error) {
      console.error("Error loading dashboard data:", error);
      alert("Failed to load dashboard data. Please check console for details.");
    }
  }
});

