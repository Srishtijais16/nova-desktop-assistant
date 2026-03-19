/**
 * WebSocket service for real-time communication with Jarvis backend
 */

// Build the default WS URL from the current page location so it works
// both in development (localhost:8000) and behind a reverse-proxy / Docker.
// VITE_WS_URL env var can override this entirely (e.g. "ws://192.168.1.10:8000/ws").
function _defaultWsUrl() {
  if (import.meta.env.VITE_WS_URL) {
    return import.meta.env.VITE_WS_URL;
  }
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${proto}//${window.location.host}/ws`;
}

class WebSocketService {
  constructor() {
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectDelay = 3000;
    this.messageHandlers = new Map();
    this.isConnected = false;
  }

  connect(url = _defaultWsUrl()) {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(url);

        this.ws.onopen = () => {
          console.log('WebSocket connected');
          this.isConnected = true;
          this.reconnectAttempts = 0;
          resolve();
        };

        this.ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            this.handleMessage(data);
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          reject(error);
        };

        this.ws.onclose = () => {
          console.log('WebSocket disconnected');
          this.isConnected = false;
          this.attemptReconnect(url);
        };
      } catch (error) {
        reject(error);
      }
    });
  }

  attemptReconnect(url) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);

      setTimeout(() => {
        this.connect(url);
      }, this.reconnectDelay);
    } else {
      console.error('Max reconnect attempts reached');
    }
  }

  handleMessage(data) {
    const { type, payload } = data;

    // Call registered handlers for this message type
    const handlers = this.messageHandlers.get(type) || [];
    handlers.forEach((handler) => handler(payload));

    // Call global handlers
    const globalHandlers = this.messageHandlers.get('*') || [];
    globalHandlers.forEach((handler) => handler(data));
  }

  on(messageType, handler) {
    if (!this.messageHandlers.has(messageType)) {
      this.messageHandlers.set(messageType, []);
    }
    this.messageHandlers.get(messageType).push(handler);
  }

  off(messageType, handler) {
    const handlers = this.messageHandlers.get(messageType);
    if (handlers) {
      const index = handlers.indexOf(handler);
      if (index > -1) {
        handlers.splice(index, 1);
      }
    }
  }

  send(type, payload = {}) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type, payload }));
    } else {
      console.error('WebSocket is not connected');
    }
  }

  sendQuery(query, userId = null, speak = false) {
    this.send('query', { query, user_id: userId, speak });
  }

  startListening() {
    this.send('start_listening');
  }

  stopListening() {
    this.send('stop_listening');
  }

  enrollSpeaker(name) {
    this.send('enroll_speaker', { name });
  }

  identifySpeaker() {
    this.send('identify_speaker');
  }

  listSpeakers() {
    this.send('list_speakers');
  }

  clearHistory(userId = null) {
    this.send('clear_history', { user_id: userId });
  }

  sendEmail(recipient, subject, message, userId = null, speak = false) {
    this.send('send_email', {
      recipient,
      subject,
      message,
      user_id: userId,
      speak,
      speak_wait: speak,
    });
  }

  getGmailStatus() {
    this.send('gmail_status');
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
      this.isConnected = false;
    }
  }
}

export const wsService = new WebSocketService();
export default wsService;
