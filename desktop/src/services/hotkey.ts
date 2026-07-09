type HotkeyHandler = () => void;

export function registerHotkey(key: string, handler: HotkeyHandler) {
  const listener = (event: KeyboardEvent) => {
    if (event.key.toLowerCase() === key.toLowerCase()) {
      handler();
    }
  };

  window.addEventListener("keydown", listener);
  return () => window.removeEventListener("keydown", listener);
}
