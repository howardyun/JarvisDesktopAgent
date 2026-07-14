import type { ChatMessage } from "../types/chat";

export default function ChatBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  const time = new Date(message.timestamp).toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div className={`max-w-[80%] rounded-xl px-4 py-2.5 text-sm leading-relaxed ${isUser ? "bg-jarvis-accent text-white rounded-br-md" : "bg-jarvis-card border border-jarvis-border rounded-bl-md"}`}>
        <div className="whitespace-pre-wrap break-words">{message.text}</div>
        <div className={`text-[10px] mt-1 ${isUser ? "text-white/60" : "text-jarvis-muted"}`}>{time}</div>
      </div>
    </div>
  );
}
