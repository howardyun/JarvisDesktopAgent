import { useState, type FormEvent, type KeyboardEvent } from "react";

export default function ChatInput({ disabled, onSend }: { disabled: boolean; onSend: (text: string) => boolean }) {
  const [text, setText] = useState("");

  const submit = () => {
    if (!text.trim()) return;
    if (onSend(text)) setText("");
  };

  return (
    <form
      onSubmit={(e: FormEvent) => { e.preventDefault(); submit(); }}
      className="flex gap-2 p-3 bg-jarvis-card border-t border-jarvis-border flex-shrink-0"
    >
      <textarea
        className="flex-1 bg-jarvis-bg border border-jarvis-border rounded-lg text-jarvis-text px-3 py-2 text-sm resize-none outline-none focus:border-jarvis-accent disabled:opacity-40 font-[inherit]"
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e: KeyboardEvent<HTMLTextAreaElement>) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); submit(); } }}
        placeholder="输入问题... (Enter 发送)"
        disabled={disabled}
        rows={2}
      />
      <button
        className="bg-jarvis-accent text-white rounded-lg px-5 text-sm font-semibold hover:opacity-85 disabled:opacity-35 disabled:cursor-not-allowed transition-opacity flex-shrink-0"
        type="submit" disabled={disabled || !text.trim()}
      >
        Send
      </button>
    </form>
  );
}
