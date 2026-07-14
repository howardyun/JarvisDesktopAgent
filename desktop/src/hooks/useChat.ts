import { useRef, useState, useEffect, useCallback } from "react";
import type { ChatMessage, FrameOcrMessage, AgentStatusMessage } from "../types/chat";

interface ChatState {
  connectionState: "connecting" | "connected" | "disconnected";
  messages: ChatMessage[];
  streamingText: string;
  isStreaming: boolean;
  latestOcr: FrameOcrMessage | null;
  agentOnline: boolean;
  lastError: string | null;
  clientCount: number;
  uptime: number;
}

let msgId = 0;
function nextId() { return `msg-${++msgId}-${Date.now()}`; }

export function useChat(url: string) {
  const [state, setState] = useState<ChatState>({
    connectionState: "disconnected",
    messages: [],
    streamingText: "",
    isStreaming: false,
    latestOcr: null,
    agentOnline: false,
    lastError: null,
    clientCount: 0,
    uptime: 0,
  });

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectDelay = useRef(1000);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const connectStart = useRef<number>(0);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;
    setState((s) => ({ ...s, connectionState: "connecting" }));
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => {
      reconnectDelay.current = 1000;
      setState((s) => ({ ...s, connectionState: "connected", lastError: null }));
    };

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        setState((prev) => {
          switch (msg.type) {
            case "chat_token":
              return { ...prev, streamingText: prev.streamingText + msg.token, isStreaming: true };
            case "chat_done": {
              const m: ChatMessage = { id: nextId(), role: "assistant", text: msg.full_answer || prev.streamingText, timestamp: Date.now() };
              return { ...prev, messages: [...prev.messages, m], streamingText: "", isStreaming: false };
            }
            case "chat_error": {
              const m: ChatMessage = { id: nextId(), role: "assistant", text: msg.error, timestamp: Date.now() };
              return { ...prev, messages: [...prev.messages, m], streamingText: "", isStreaming: false, lastError: msg.error };
            }
            case "frame_ocr":
              return { ...prev, latestOcr: msg as FrameOcrMessage };
            case "agent_status": {
              const st = msg as AgentStatusMessage;
              if (st.status === "connected") connectStart.current = Date.now();
              return { ...prev, agentOnline: st.status === "connected", clientCount: st.client_count ?? prev.clientCount };
            }
            default:
              return prev;
          }
        });
      } catch { /* ignore */ }
    };

    ws.onclose = () => {
      wsRef.current = null;
      setState((s) => ({ ...s, connectionState: "disconnected", agentOnline: false, isStreaming: false }));
      const d = reconnectDelay.current;
      reconnectDelay.current = Math.min(d * 2, 30_000);
      reconnectTimer.current = setTimeout(connect, d);
    };
    ws.onerror = () => ws.close();
  }, [url]);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectTimer.current != null) clearTimeout(reconnectTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  useEffect(() => {
    const t = setInterval(() => {
      setState((prev) => {
        if (prev.agentOnline && connectStart.current > 0) return { ...prev, uptime: Date.now() - connectStart.current };
        return prev;
      });
    }, 1000);
    return () => clearInterval(t);
  }, []);

  const sendQuestion = useCallback((text: string) => {
    const ws = wsRef.current;
    if (ws?.readyState !== WebSocket.OPEN) return false;
    const userMsg: ChatMessage = { id: nextId(), role: "user", text: text.trim(), timestamp: Date.now() };
    setState((prev) => ({ ...prev, messages: [...prev.messages, userMsg], streamingText: "", isStreaming: true, lastError: null }));
    ws.send(JSON.stringify({ type: "chat_question", text: text.trim(), timestamp: Date.now() / 1000 }));
    return true;
  }, []);

  return { ...state, sendQuestion };
}
