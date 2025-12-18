import { callApi } from './api.js'; 

document.addEventListener("DOMContentLoaded", () => {
  initScanner();
});

function initScanner() {
  const scanBtn = document.getElementById("startScanBtn");
  const scanStatus = document.getElementById("scanStatus");
  const progressBar = document.getElementById("progressBar");
  const vulnList = document.getElementById("vulnList");

  if (scanBtn) {
      scanBtn.addEventListener("click", startScan);
  }

  async function startScan() {
      if (!scanStatus || !progressBar || !vulnList) return; 

      const urlToScan = prompt("Enter URL to scan (e.g., https://example.com):");
      if (!urlToScan) {
          alert("Scan cancelled. No URL provided.");
          return;
      }

      scanStatus.textContent = " Scanning...";
      progressBar.style.width = "0%";
      vulnList.innerHTML = "";

      let progress = 0;
      const interval = setInterval(() => {
          progress += 10;
          if (progress <= 100) { 
            progressBar.style.width = `${progress}%`;
          }
      }, 200); 

      try {
          const response = await callApi('/scanner/scan', 'POST', { url: urlToScan });
          clearInterval(interval); 
          progressBar.style.width = "100%"; 

          if (response.success) {
              scanStatus.textContent = " Scan Complete";
              const vulnerabilities = response.results.vulnerabilities;
              if (vulnerabilities && vulnerabilities.length > 0) {
                  vulnerabilities.forEach((vuln) => {
                      const li = document.createElement("li");
                      li.textContent = vuln;
                      vulnList.appendChild(li);
                  });
              } else {
                  const li = document.createElement("li");
                  li.textContent = "No specific vulnerabilities detected.";
                  vulnList.appendChild(li);
              }
          } else {
              scanStatus.textContent = " Scan Failed";
              const li = document.createElement("li");
              li.textContent = `Error: ${response.message || 'Unknown error'}`;
              vulnList.appendChild(li);
              console.error("Backend scan error:", response.details);
          }
      } catch (error) {
          clearInterval(interval); 
          scanStatus.textContent = " Scan Failed";
          const li = document.createElement("li");
          li.textContent = `Network/API Error: ${error.message}`;
          vulnList.appendChild(li);
          console.error("Frontend scan error:", error);
      }
  }
}

