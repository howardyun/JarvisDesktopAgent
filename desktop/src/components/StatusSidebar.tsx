import type { FrameOcrMessage } from "../types/chat";

function fmtUptime(ms: number): string {
  if (ms <= 0) return "--";
  const s = Math.floor(ms / 1000);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  if (h > 0) return `${h}h ${m}m`;
  if (m > 0) return `${m}m ${s % 60}s`;
  return `${s}s`;
}

interface Props {
  agentOnline: boolean;
  connectionState: string;
  clientCount: number;
  uptime: number;
  latestOcr: FrameOcrMessage | null;
}

export default function StatusSidebar({ agentOnline, connectionState, clientCount, uptime, latestOcr }: Props) {
  const backendOk = connectionState === "connected";

  return (
    <aside className="hidden lg:flex flex-col w-64 bg-jarvis-card border-l border-jarvis-border flex-shrink-0 overflow-y-auto custom-scrollbar">
      <div className="p-3 border-b border-jarvis-border">
        <div className="text-xs text-jarvis-muted mb-2 font-semibold uppercase tracking-wide">Status</div>
        <Row label="Backend" ok={backendOk} detail={connectionState} />
        <Row label="Observer" ok={agentOnline} detail={agentOnline ? "Online" : "Offline"} />
        <div className="text-xs text-jarvis-muted mt-2">Clients: {clientCount} · Uptime: {fmtUptime(uptime)}</div>
      </div>
      <div className="p-3 border-b border-jarvis-border">
        <div className="text-xs text-jarvis-muted mb-2 font-semibold uppercase tracking-wide">Stats</div>
        {latestOcr ? (
          <div className="text-xs text-jarvis-muted space-y-1">
            <div className="flex justify-between"><span>OCR</span><span className="text-jarvis-text">{latestOcr.ocr_latency_ms}ms</span></div>
            <div className="flex justify-between"><span>Resolution</span><span className="text-jarvis-text">{latestOcr.image_shape[1]}x{latestOcr.image_shape[0]}</span></div>
            <div className="flex justify-between"><span>Blocks</span><span className="text-jarvis-text">{latestOcr.text_blocks.length}</span></div>
          </div>
        ) : <div className="text-xs text-jarvis-muted italic">--</div>}
      </div>
    </aside>
  );
}

function Row({ label, ok, detail }: { label: string; ok: boolean; detail: string }) {
  return (
    <div className="flex items-center gap-2 text-xs py-0.5">
      <span className={`w-2 h-2 rounded-full ${ok ? "bg-jarvis-green shadow-[0_0_5px_#3fb950]" : "bg-jarvis-red shadow-[0_0_5px_#f85149]"}`} />
      <span className="text-jarvis-text">{label}</span>
      <span className="text-jarvis-muted ml-auto">{detail}</span>
    </div>
  );
}
