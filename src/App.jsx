import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";

const App = () => {
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    const fetchMessages = async () => {
      try {
        // Fetch from both servers
        const [res1, res2] = await Promise.all([
          axios.get("http://localhost:8000/api/messages"), // Slack+Gemini
          axios.get("http://localhost:8001/api/messages"), // Discord+Telegram
        ]);

        // Combine all messages
        const combined = [...res1.data.messages, ...res2.data.messages];

        // Optional: sort newest first (if timestamps are added later)
        combined.sort((a, b) => (b.timestamp || 0) - (a.timestamp || 0));

        setMessages(combined);
      } catch (err) {
        console.error("Error fetching messages:", err);
      }
    };

    fetchMessages();
    const interval = setInterval(fetchMessages, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="container">
      <h1>💬 Multi-Platform Bot Dashboard</h1>
      {messages.length === 0 && <p>No messages yet...</p>}
      <div className="messages-grid">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`message-card ${msg.platform.toLowerCase()}`}
          >
            <h3>{msg.platform}</h3>
            <p>
              <strong>{msg.username}</strong>: {msg.user_message}
            </p>
            <p>🤖 {msg.ai_reply || msg.bot_reply || "No AI reply"}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default App;
