import { Send } from "lucide-react";
import { useState } from "react";

export function ChatPanel() {
  const [message, setMessage] = useState("");

  return (
    <section className="chat-panel" aria-label="Chat">
      <div className="chat-history">
        <p className="muted">Ready for a desktop task.</p>
      </div>
      <form
        className="chat-input"
        onSubmit={(event) => {
          event.preventDefault();
          setMessage("");
        }}
      >
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Ask Jarvis..."
        />
        <button type="submit" aria-label="Send message">
          <Send size={18} />
        </button>
      </form>
    </section>
  );
}
