document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("ai-assistant-form");
  const input = document.getElementById("ai-assistant-input");
  const chatLog = document.getElementById("ai-chat-log");

  if (!form || !input || !chatLog) {
    return;
  }

  function appendBubble(text, isUser) {
    const bubble = document.createElement("div");
    bubble.className = isUser
      ? "p-2 mb-2 bg-light rounded small"
      : "p-2 mb-2 bg-success-subtle rounded small";
    bubble.textContent = text;
    chatLog.appendChild(bubble);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const message = input.value.trim();
    if (!message) {
      return;
    }

    appendBubble(message, true);
    input.value = "";
    input.disabled = true;

    try {
      const res = await fetch("/api/assistant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      const data = await res.json();
      appendBubble(data.reply || "I can pass you to a member of the team for that.", false);
    } catch (err) {
      appendBubble("Could not reach the assistant right now.", false);
    } finally {
      input.disabled = false;
      input.focus();
    }
  });
});