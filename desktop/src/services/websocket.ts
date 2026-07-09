export function connectObserverSocket(url: string) {
  const socket = new WebSocket(url);
  return socket;
}
