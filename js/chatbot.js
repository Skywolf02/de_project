

document.addEventListener("DOMContentLoaded", () => {
  initChatbot();
});

function initChatbot() {
  const input = document.getElementById("chat-input");
  const sendBtn = document.getElementById("send-btn");
  const chatWindow = document.querySelector(".chat-window");

  if (sendBtn) {
      sendBtn.addEventListener("click", () => {
          if (!input || !chatWindow) return; 

          const userInput = input.value.trim();
          if (userInput === "") return;

          const userMsg = document.createElement("div");
          userMsg.classList.add("chat-message", "user-message");
          userMsg.textContent = userInput;
          chatWindow.appendChild(userMsg);

          input.value = "";

          setTimeout(() => {
              const botMsg = document.createElement("div");
              botMsg.classList.add("chat-message", "bot-message");
              
              let botResponseText = "I'm a simple chatbot. How can I help with general cybersecurity questions?";
              if (userInput.toLowerCase().includes("firewall")) {
                  botResponseText = "A firewall monitors and filters network traffic. It can block unauthorized access.";
              } else if (userInput.toLowerCase().includes("password")) {
                  botResponseText = "Use strong, unique passwords and a password manager. Consider two-factor authentication.";
              } else if (userInput.toLowerCase().includes("scan")) {
                  botResponseText = "A security scanner checks for vulnerabilities in your system or applications.";
              } else if (userInput.toLowerCase().includes("data leak")) {
                  botResponseText = "Data leak alerts notify you if your personal information has been exposed in a breach.";
              } else if (userInput.toLowerCase().includes("sandbox")) {
                  botResponseText = "A sandbox is an isolated environment to run suspicious programs safely without affecting your main system.";
              } else if (userInput.toLowerCase().includes("hello") || userInput.toLowerCase().includes("hi")) {
                  botResponseText = "Hello there! What cybersecurity topic are you interested in?";
              }

              botMsg.textContent = botResponseText;
              chatWindow.appendChild(botMsg);
              chatWindow.scrollTop = chatWindow.scrollHeight;
          }, 800);
      });

      input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
          sendBtn.click();
        }
      });
  }
}

