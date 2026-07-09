import { ChatPanel } from "./components/ChatPanel";
import { FloatingButton } from "./components/FloatingButton";
import { ScreenPreview } from "./components/ScreenPreview";
import { SettingsPanel } from "./components/SettingsPanel";
import "./styles/global.css";

export default function App() {
  return (
    <main className="app-shell">
      <aside className="sidebar">
        <h1>Jarvis</h1>
        <SettingsPanel />
      </aside>
      <section className="workspace">
        <ScreenPreview />
        <ChatPanel />
      </section>
      <FloatingButton />
    </main>
  );
}
