import { callApi } from './api.js'; 

document.addEventListener("DOMContentLoaded", () => {
  initFirewall();
});

async function initFirewall() {
  const firewallStatusElem = document.getElementById("firewallStatus");
  const appNameInput = document.getElementById("appName");
  const ruleTypeSelect = document.getElementById("ruleType");
  const rulesList = document.getElementById("rulesList");

 
  try {
    const statusResponse = await callApi('/firewall/status');
    if (statusResponse.success !== false) {
      firewallStatusElem.textContent = statusResponse.status;
    } else {
      firewallStatusElem.textContent = "Error";
      console.error("Failed to load firewall status:", statusResponse.message);
    }
  } catch (error) {
    console.error("Error loading firewall status:", error);
    firewallStatusElem.textContent = "Error";
  }

  
  await displayRules();

  window.toggleFirewall = async function () {
    try {
      const response = await callApi('/firewall/toggle', 'POST');
      if (response.success) {
        firewallStatusElem.textContent = response.status;
        alert(`Firewall toggled to: ${response.status}`);
      } else {
        alert("Failed to toggle firewall: " + response.message);
      }
    } catch (error) {
      console.error("Error toggling firewall:", error);
      alert("Error toggling firewall. Please try again.");
    }
  };

  window.addRule = async function () {
    if (!appNameInput || !ruleTypeSelect || !rulesList) return; 

    const app = appNameInput.value.trim();
    const action = ruleTypeSelect.value; 

    if (!app) {
        alert("Please enter an application name.");
        return;
    }

    try {
        const response = await callApi('/firewall/add_rule', 'POST', { appName: app, ruleType: action, action: action }); // 'action' is redundant but matches backend
        if (response.success) {
            alert("Rule added successfully!");
            appNameInput.value = "";
            await displayRules(); 
        } else {
            alert("Failed to add rule: " + response.message);
        }
    } catch (error) {
        console.error("Error adding rule:", error);
        alert("Error adding rule. Please try again.");
    }
  };

  async function displayRules() {
    if (!rulesList) return; 

    rulesList.innerHTML = "";
    try {
      const response = await callApi('/firewall/rules');
      if (response.success !== false) {
        response.rules.forEach(rule => {
            const ruleDiv = document.createElement("div");
            ruleDiv.classList.add("rule-entry"); 
            ruleDiv.textContent = `${rule.app_name} - ${rule.type}`;
            rulesList.appendChild(ruleDiv);
        });
      } else {
        console.error("Failed to load firewall rules:", response.message);
      }
    } catch (error) {
      console.error("Error displaying rules:", error);
    }
  }
}

