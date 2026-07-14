import { useRef, useEffect } from "react";
import type { ChatMessage } from "../types/chat";
import ChatBubble from "./ChatBubble";
import StreamingBubble from "./StreamingBubble";

interface Props {
  messages: ChatMessage[];
  streamingText: string;
  isStreaming: boolean;
}

export default function ChatView({ messages, streamingText, isStreaming }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 120;
    if (nearBottom || isStreaming) bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streamingText, isStreaming]);

  return (
    <div ref={containerRef} className="flex-1 overflow-y-auto custom-scrollbar px-4 py-4">
      {messages.length === 0 && !isStreaming && (
        <div className="flex flex-col items-center justify-center h-full text-jarvis-muted">
          <div className="text-4xl mb-3">J</div>
          <div className="text-sm">Jarvis Desktop Agent</div>
          <div className="text-xs mt-1">我能看到你的屏幕。问我任何问题。</div>
        </div>
      )}
      <div className="flex flex-col gap-3 max-w-3xl mx-auto">
        {messages.map((msg) => <ChatBubble key={msg.id} message={msg} />)}
        {isStreaming && <StreamingBubble text={streamingText} />}
      </div>
      <div ref={bottomRef} />
    </div>
  );
}
