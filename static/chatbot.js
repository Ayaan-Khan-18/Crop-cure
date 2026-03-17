// Prevent multiple initialization
if (window.chatbotInitialized) {
	console.log("Chatbot already initialized");
} else {
	window.chatbotInitialized = true;

	console.log("Initializing chatbot...");

	// Function to initialize chatbot
	function initializeChatbot() {
		console.log("Running chatbot initialization");

		// Check if chatbot already exists
		if (document.getElementById("chatWindow")) {
			console.log("Chatbot window already exists");
			return;
		}

		// Inject chatbot popup HTML into the body
		const chatbotHTML = `
      <div id="chatWindow" style="
        position: fixed;
        bottom: 80px;
        right: 20px;
        width: 300px;
        max-height: 400px;
        background: white;
        border: 1px solid #ccc;
        border-radius: 10px;
        box-shadow: 0 0 15px rgba(0,0,0,0.1);
        display: none;
        z-index: 1000;
        overflow: hidden;
        font-family: 'Segoe UI', sans-serif;">
        <div style="background: #2d7c3f; color: white; padding: 10px 15px; display: flex; justify-content: space-between; align-items: center;">
          <span><strong>CropBot</strong></span>
          <button id="closeChat" style="background:none; border:none; color:white; font-size:18px; cursor:pointer; padding:0; width:20px; height:20px;">&times;</button>
        </div>
        <div id="chatBody" style="padding: 10px; height: 250px; overflow-y: auto; font-size: 14px;">
          <div class="bot-msg">👋 Hi there! How can I help you today?</div>
          <div class="bot-msg">Choose an option below or type your request:</div>
          <div style="margin-top: 10px;">
            <button class="btn btn-sm btn-outline-success mb-2 w-100" onclick="window.location.href='/disease-checker'">🔍 Check Disease</button>
            <button class="btn btn-sm btn-outline-success w-100" onclick="window.location.href='/beforeDisease'">☀️ Pre-Disease Remedies</button>
          </div>
        </div>
        <div style="padding: 10px; border-top: 1px solid #eee;">
          <input type="text" id="userInput" class="form-control form-control-sm" placeholder="Type a message..." />
        </div>
      </div>
    `;

		// Append chatbot HTML to body
		document.body.insertAdjacentHTML("beforeend", chatbotHTML);
		console.log("Chatbot HTML injected");

		// Set up event listeners
		setupEventListeners();
	}

	function setupEventListeners() {
		console.log("Setting up event listeners");

		// Get elements
		const chatTrigger = document.getElementById("chatTrigger");
		const chatWindow = document.getElementById("chatWindow");
		const closeChat = document.getElementById("closeChat");
		const userInput = document.getElementById("userInput");
		const chatBody = document.getElementById("chatBody");

		console.log("Chat trigger found:", !!chatTrigger);
		console.log("Chat window found:", !!chatWindow);

		// Toggle chat window
		if (chatTrigger) {
			// Remove any existing listeners
			chatTrigger.onclick = null;

			chatTrigger.addEventListener("click", function (e) {
				console.log("Chat trigger clicked");
				e.preventDefault();
				if (chatWindow) {
					const isVisible = chatWindow.style.display === "block";
					chatWindow.style.display = isVisible ? "none" : "block";
					console.log(
						"Chat window toggled to:",
						!isVisible ? "visible" : "hidden"
					);
				}
			});
		}

		// Close chat
		if (closeChat) {
			closeChat.addEventListener("click", function (e) {
				console.log("Close chat clicked");
				e.preventDefault();
				if (chatWindow) {
					chatWindow.style.display = "none";
				}
			});
		}

		// Handle user input
		if (userInput) {
			userInput.addEventListener("keypress", function (e) {
				if (e.key === "Enter" && this.value.trim() !== "") {
					console.log("User input:", this.value);
					const input = this.value.toLowerCase().trim();

					// Add user message
					const userMessage = document.createElement("div");
					userMessage.className = "user-msg";
					userMessage.textContent = this.value;
					userMessage.style.cssText =
						"background-color: #d9edf7; color: #31708f; text-align: right; padding: 8px 12px; margin: 6px 0; border-radius: 16px; max-width: 80%; float: right; clear: both;";
					chatBody.appendChild(userMessage);

					// Clear input
					this.value = "";

					// Add bot response
					const botMessage = document.createElement("div");
					botMessage.className = "bot-msg";
					botMessage.style.cssText =
						"background-color: #e9fbe8; color: #2d7c3f; text-align: left; padding: 8px 12px; margin: 6px 0; border-radius: 16px; max-width: 80%; float: left; clear: both;";

					if (input.includes("check") || input.includes("disease")) {
						botMessage.textContent =
							"Taking you to the Disease Checker page...";
						chatBody.appendChild(botMessage);
						setTimeout(
							() => (window.location.href = "/disease-checker"),
							1000
						);
					} else if (
						input.includes("pre") ||
						input.includes("remedy") ||
						input.includes("prevention")
					) {
						botMessage.textContent =
							"Sure! Redirecting to Pre-Disease Remedies...";
						chatBody.appendChild(botMessage);
						setTimeout(
							() => (window.location.href = "/disease-checker"),
							1000
						);
					} else if (input.includes("home")) {
						botMessage.textContent =
							"Taking you to the home page...";
						chatBody.appendChild(botMessage);
						setTimeout(
							() => (window.location.href = "/home"),
							1000
						);
					} else if (input.includes("contact")) {
						botMessage.textContent =
							"Redirecting to the contact page...";
						chatBody.appendChild(botMessage);
						setTimeout(
							() => (window.location.href = "/contact"),
							1000
						);
					} else if (input.includes("feedback")) {
						botMessage.textContent =
							"Taking you to the feedback page...";
						chatBody.appendChild(botMessage);
						setTimeout(
							() => (window.location.href = "/feedback"),
							1000
						);
					} else if (input.includes("help")) {
						botMessage.innerHTML = `I can help you with:<br>
              • Disease checking<br>
              • Pre-disease remedies<br>
              • Navigation to different pages<br>
              Try typing "check disease" or "pre disease"`;
						chatBody.appendChild(botMessage);
					} else {
						botMessage.textContent =
							"I'm here to guide you with crop disease detection and prevention. Try typing 'check disease', 'pre disease', or 'help' for more options.";
						chatBody.appendChild(botMessage);
					}

					// Clear floats and scroll to bottom
					const clearDiv = document.createElement("div");
					clearDiv.style.clear = "both";
					chatBody.appendChild(clearDiv);

					chatBody.scrollTop = chatBody.scrollHeight;
				}
			});
		}
	}

	// Initialize when DOM is ready
	if (document.readyState === "loading") {
		document.addEventListener("DOMContentLoaded", initializeChatbot);
	} else {
		// DOM is already ready
		initializeChatbot();
	}

	// Also try with a small delay to ensure all elements are loaded
	setTimeout(function () {
		if (!document.getElementById("chatWindow")) {
			console.log("Retrying chatbot initialization...");
			initializeChatbot();
		}
	}, 100);

	// jQuery fallback if available
	if (typeof $ !== "undefined") {
		$(document).ready(function () {
			console.log("jQuery ready, ensuring chatbot is initialized");
			if (!document.getElementById("chatWindow")) {
				initializeChatbot();
			}
		});
	}
}
