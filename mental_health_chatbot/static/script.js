const chatBox = document.getElementById("chat-box");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const clearBtn = document.getElementById("clear-btn");

const WELCOME = "Hi! I'm here to listen. How are you feeling today?";

let history = [];       // remembered only until the page is refreshed
let chatNumber = 0;     // changes when the chat is cleared

// Add one message bubble to the screen
function addMessage(text, sender) {
  const bubble = document.createElement("div");
  bubble.className = "message " + sender;
  bubble.textContent = text;   // textContent is safe against injected HTML
  chatBox.appendChild(bubble);
  chatBox.scrollTop = chatBox.scrollHeight;
  return bubble;
}

// Show the three bouncing dots
function showTyping() {
  const bubble = addMessage("", "bot");
  bubble.classList.add("typing");
  bubble.innerHTML = "<span></span><span></span><span></span>";
  chatBox.scrollTop = chatBox.scrollHeight;
  return bubble;
}

chatForm.addEventListener("submit", async function (event) {
  event.preventDefault();   // stop the page from reloading

  const message = userInput.value.trim();
  if (!message || sendBtn.disabled) return;

  const myChat = chatNumber;
  addMessage(message, "user");
  userInput.value = "";
  sendBtn.disabled = true;
  const typing = showTyping();

  let reply;
  let success = false;
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message, history: history })
    });
    const data = await response.json();
    reply = data.reply;
    success = response.ok;
  } catch (error) {
    console.error(error);
    reply = "Sorry, I'm having trouble connecting. Please try again in a moment.";
  }

  // If the user pressed Clear Chat while waiting, ignore this reply
  if (myChat !== chatNumber) return;

  typing.remove();
  addMessage(reply, "bot");
  if (success) {
    history.push({ role: "user", text: message });
    history.push({ role: "model", text: reply });
  }
  sendBtn.disabled = false;
  userInput.focus();
});

clearBtn.addEventListener("click", function () {
  chatNumber += 1;
  history = [];
  chatBox.innerHTML = "";
  sendBtn.disabled = false;
  addMessage(WELCOME, "bot");
});

addMessage(WELCOME, "bot");
