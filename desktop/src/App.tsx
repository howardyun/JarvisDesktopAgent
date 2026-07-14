import { useChat } from "./hooks/useChat";
import ChatView from "./components/ChatView";
import ChatInput from "./components/ChatInput";
import ScreenPreview from "./components/ScreenPreview";
import StatusSidebar from "./components/StatusSidebar";
import "./styles/global.css";

const WS_URL = `/ws/chat`;

export default function App() {
  const { connectionState, agentOnline, clientCount, uptime, messages, streamingText, isStreaming, latestOcr, lastError, sendQuestion } = useChat(WS_URL);
  const connected = connectionState === "connected";

  return (
    <div className="flex h-screen max-w-6xl mx-auto">
      <div className="flex-1 flex flex-col min-w-0">
        <div className="grid grid-rows-[1fr_auto] flex-1 min-h-0">
          <ScreenPreview latestOcr={latestOcr} />
          <div className="flex flex-col flex-1 min-h-0">
            <ChatView messages={messages} streamingText={streamingText} isStreaming={isStreaming} />
          </div>
        </div>
        {lastError && <div className="px-4 py-1.5 bg-jarvis-red/10 text-jarvis-red text-xs border-t border-jarvis-red/20">{lastError}</div>}
        <ChatInput disabled={!connected || isStreaming} onSend={sendQuestion} />
      </div>
      <StatusSidebar agentOnline={agentOnline} connectionState={connectionState} clientCount={clientCount} uptime={uptime} latestOcr={latestOcr} />
    </div>
  );
}
