

document.addEventListener("DOMContentLoaded", () => {
    const contentDiv = document.getElementById("content");
    const navLinks = document.querySelectorAll(".nav-links a");

    async function loadContent(pagePath) {
        try {
            const response = await fetch(pagePath);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const html = await response.text();
            contentDiv.innerHTML = html;
            const scripts = contentDiv.querySelectorAll('script');
            scripts.forEach(script => {
                const newScript = document.createElement('script');
                if (script.src) {
                    newScript.src = script.src;
                } else {
                    newScript.textContent = script.textContent;
                }
                document.body.appendChild(newScript);
                document.body.removeChild(newScript); 
            });
        } catch (err) {
            console.error("Failed to load page:", err);
            contentDiv.innerHTML = `<p style="color:red;">Failed to load content: ${err.message}</p>`;
        }
    }

    navLinks.forEach(link => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            const page = e.target.getAttribute("data-page");
            if (page) {
                window.location.href = `../html/${page}`; 
            }
        });
    });

});

