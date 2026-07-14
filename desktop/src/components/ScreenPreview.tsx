import type { FrameOcrMessage } from "../types/chat";

export default function ScreenPreview({ latestOcr }: { latestOcr: FrameOcrMessage | null }) {
  return (
    <section className="screen-preview border border-jarvis-border rounded-lg bg-jarvis-card overflow-hidden flex flex-col" aria-label="Screen preview">
      <div className="px-3 py-2 text-xs text-jarvis-muted font-semibold uppercase tracking-wide border-b border-jarvis-border">
        Screen Preview
      </div>
      {latestOcr ? (
        <div className="flex-1 overflow-y-auto custom-scrollbar p-3">
          <div className="text-xs text-jarvis-accent mb-1 truncate" title={latestOcr.window_title}>
            {latestOcr.process_name || "unknown"}
          </div>
          <pre className="text-xs text-jarvis-text whitespace-pre-wrap break-all leading-relaxed">
            {latestOcr.full_text || "(empty)"}
          </pre>
        </div>
      ) : (
        <div className="flex-1 flex items-center justify-center text-jarvis-muted text-xs">Waiting for screen data...</div>
      )}
    </section>
  );
}
