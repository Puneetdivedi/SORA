import React, { useState, useEffect, useRef } from "react";
import './styles.css';

function useAutoScroll(dep) {
  const ref = useRef(null);
  useEffect(() => {
    if (ref.current) ref.current.scrollTop = ref.current.scrollHeight;
  }, [dep]);
  return ref;
}

function App() {
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hi — I\'m Sora. How can I help today?' }
  ]);
  const [input, setInput] = useState('');
  const [dark, setDark] = useState(false);
  const scrollRef = useAutoScroll(messages);
  const API_BASE = (typeof window !== 'undefined' && window.location && window.location.protocol === 'file:') ? 'http://127.0.0.1:8000' : '';

  function send() {
    if (!input.trim()) return;
    const userMsg = { role: 'user', text: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    // Add a typing indicator
    const typingId = Date.now();
    setMessages(prev => [...prev, { role: 'assistant', text: '...', meta: { typingId } }]);

    // Call backend chat API
    fetch(`${API_BASE}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: input })
    })
      .then(async res => {
        if (!res.ok) throw new Error('Network response was not ok')
        const data = await res.json();
        const text = data.response || data?.choices?.[0]?.text || JSON.stringify(data);
        setMessages(prev => {
          // remove typing indicator
          const filtered = prev.filter(m => !(m.meta && m.meta.typingId === typingId));
          return [...filtered, { role: 'assistant', text }];
        });
      })
      .catch(err => {
        // fallback reply
        setMessages(prev => prev.map(m => (m.meta && m.meta.typingId === typingId) ? { role: 'assistant', text: "Sorry, I couldn't reach the backend." } : m));
        console.error('Chat error', err);
      });
  }

  function onKey(e) {
    if (e.key === 'Enter') send();
  }

  return (
    <div className={"preview-root " + (dark ? 'dark' : 'light')}>
      <div className="page">
        <div className="panel">
          <header className="app-header">
            <div className="left">
              <div className="avatar">S</div>
              <div className="title">Sora</div>
            </div>
            <div className="right">
              <button className="icon-btn" onClick={() => setDark(!dark)} aria-label="Toggle theme">
                {dark ? '🌙' : '☀️'}
              </button>
            </div>
          </header>

          <main className="phone-frame">
            <div className="phone-screen">
              <div className="status-bar">
                <div>9:41</div>
                <div>● ● ●</div>
              </div>

              <div className="chat-area" ref={scrollRef}>
                {messages.map((m, i) => (
                  <div key={i} className={"bubble " + (m.role === 'user' ? 'user' : 'assistant')} data-typing={m.text === '...' ? 'true' : 'false'}>
                    <div className="bubble-text">
                      {m.text === '...'
                        ? <span className="typing-dots"><span></span><span></span><span></span></span>
                        : m.text
                      }
                    </div>
                  </div>
                ))}
              </div>

              <div className="composer">
                <input
                  className="compose-input"
                  placeholder="Ask Sora anything..."
                  value={input}
                  onChange={e => setInput(e.target.value)}
                  onKeyDown={onKey}
                />
                <button className="send-btn" onClick={send} aria-label="Send">Send</button>
              </div>
            </div>

            <nav className="bottom-nav">
              <button className="nav-item active">Chat</button>
              <button className="nav-item">Notes</button>
              <button className="nav-item">Reminders</button>
              <button className="nav-item">Plan</button>
            </nav>
          </main>
        </div>

        <aside className="info">
          <h2>Mobile Preview</h2>
          <p>This interactive preview simulates how the Sora mobile app will look on Android or iPhone.</p>
          <ul>
            <li>Mobile-first layout</li>
            <li>Smooth animations and responsive frame</li>
            <li>Light / Dark modes</li>
          </ul>
        </aside>
      </div>
    </div>
  );
}

export default App;
