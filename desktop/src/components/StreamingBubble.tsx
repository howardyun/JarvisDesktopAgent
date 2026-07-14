export default function StreamingBubble({ text }: { text: string }) {
  return (
    <div className="flex justify-start">
      <div className="max-w-[80%] rounded-xl rounded-bl-md px-4 py-2.5 text-sm leading-relaxed bg-jarvis-card border border-jarvis-accent/30">
        <span className="whitespace-pre-wrap break-words">{text}</span>
        <span className="animate-cursor" />
      </div>
    </div>
  );
}
