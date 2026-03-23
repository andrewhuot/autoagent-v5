import { useState, useEffect, useCallback, useRef } from 'react';
import { WS_BASE } from '../api/client';
import type { WSMessage } from '../types';

export function useWebSocket(experimentId: string | null) {
  const [messages, setMessages] = useState<WSMessage[]>([]);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!experimentId) return;

    const ws = new WebSocket(`${WS_BASE}/experiments/${experimentId}`);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onmessage = (e) => {
      try {
        const msg = JSON.parse(e.data) as WSMessage;
        setMessages((prev) => [...prev, msg]);
      } catch {
        // ignore malformed messages
      }
    };
    ws.onerror = () => setConnected(false);
    ws.onclose = () => setConnected(false);

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [experimentId]);

  const clearMessages = useCallback(() => setMessages([]), []);

  return { messages, connected, clearMessages };
}
