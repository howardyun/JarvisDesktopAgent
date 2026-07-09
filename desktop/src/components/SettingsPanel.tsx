export function SettingsPanel() {
  return (
    <section className="settings-panel" aria-label="Settings">
      <label>
        <span>Observe screen</span>
        <input type="checkbox" defaultChecked />
      </label>
      <label>
        <span>Require confirmations</span>
        <input type="checkbox" defaultChecked />
      </label>
    </section>
  );
}
