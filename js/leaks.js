import { callApi } from './api.js'; 

document.addEventListener("DOMContentLoaded", () => {
    const checkBtn = document.querySelector('.form-section button');
    const inputField = document.querySelector('.form-section input[type="text"]');
    const statusParagraph = document.querySelector('.alert-section .status');
    const leakDetailsDiv = document.getElementById('leakDetails'); 

    if (checkBtn && inputField && statusParagraph) {
        checkBtn.addEventListener('click', async () => {
            const identity = inputField.value.trim();
            if (!identity) {
                alert("Please enter an email or phone number to check.");
                return;
            }

            statusParagraph.textContent = "Checking for leaks...";
            statusParagraph.classList.remove('safe', 'danger');
            if (leakDetailsDiv) leakDetailsDiv.innerHTML = ''; 

            try {
                const response = await callApi('/data_leak/check', 'POST', { identity: identity });

                if (response.success) {
                    const results = response.results;
                    if (results.status === 'breached') {
                        statusParagraph.textContent = ` Leaks found for ${identity}!`;
                        statusParagraph.classList.add('danger');
                        if (leakDetailsDiv) {
                            const ul = document.createElement('ul');
                            results.details.forEach(breach => {
                                const li = document.createElement('li');
                                li.textContent = `${breach.Name} (${breach.Domain}) - ${breach.Description}`;
                                ul.appendChild(li);
                            });
                            leakDetailsDiv.appendChild(ul);
                        }
                    } else if (results.status === 'not_breached') {
                        statusParagraph.textContent = ` No leaks found for ${identity}.`;
                        statusParagraph.classList.add('safe');
                    } else {
                        statusParagraph.textContent = `Error: ${results.message || 'Unknown status'}`;
                        statusParagraph.classList.add('danger');
                    }
                } else {
                    statusParagraph.textContent = `Error: ${response.message || 'Failed to check leaks'}`;
                    statusParagraph.classList.add('danger');
                }
            } catch (error) {
                console.error("Error checking data leak:", error);
                statusParagraph.textContent = `Network Error: ${error.message}`;
                statusParagraph.classList.add('danger');
            }
        });
    }
});

