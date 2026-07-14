export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  text: string;
  timestamp: number;
}

export interface FrameOcrMessage {
  type: "frame_ocr";
  timestamp: number;
  ocr_latency_ms: number;
  image_shape: number[];
  text_blocks: { text: string; confidence: number; bbox: number[][]; center: [number, number] }[];
  full_text: string;
  window_title: string;
  process_name: string;
}

export interface AgentStatusMessage {
  type: "agent_status";
  status: "connected" | "disconnected";
  timestamp: number;
  client_count: number;
}
