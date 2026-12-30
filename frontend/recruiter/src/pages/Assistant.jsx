
import { useEffect, useRef, useState } from "react";
import { Bot, Send, Plus, MessageSquare } from "lucide-react";
import { chatService } from "../api/chatService";

const KEY = "recruiter_chat_thread_id";

const welcomeMessage = {
  role: "assistant",
  content:
    "Hello! I'm your Employer AI Recruiter. I can help you explore candidates, review job pipelines and manage recruitment workflows. What would you like to do?"
};

export default function Assistant() {
  const [threadId, setThreadId] = useState(
    () => sessionStorage.getItem(KEY) || null
  );

  const [messages, setMessages] = useState([welcomeMessage]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  const bottom = useRef(null);

  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const fresh = () => {
    setThreadId(null);
    sessionStorage.removeItem(KEY);
    setMessages([{
      role: "assistant",
      content: "New conversation started. How can I help with your recruitment workflow?"
    }]);
    setError("");
  };

  const send = async e => {
    e.preventDefault();

    const text = input.trim();
    if (!text || sending) return;

    setInput("");
    setError("");
    setMessages(previous => [
      ...previous,
      { role: "user", content: text }
    ]);
    setSending(true);

    try {
      const result = await chatService.sendMessage(text, threadId);

      if (result.thread_id) {
        setThreadId(result.thread_id);
        sessionStorage.setItem(KEY, result.thread_id);
      }

      setMessages(previous => [
        ...previous,
        {
          role: "assistant",
          content: result.response || "No response was returned."
        }
      ]);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "The AI Recruiter could not process this message."
      );
    } finally {
      setSending(false);
    }
  };

  return (
    <section className="module-page assistant-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">LANGGRAPH-POWERED</span>
          <h1>AI Recruiter</h1>
          <p>Your conversational assistant for employer recruitment workflows.</p>
        </div>
        <button className="secondary-button" onClick={fresh}>
          <Plus size={16}/> New Conversation
        </button>
      </div>

      <div className="chat-shell">
        <div className="chat-top">
          <div className="chat-agent-icon"><Bot/></div>
          <div>
            <strong>Employer AI Agent</strong>
            <span><i/> Connected to recruiter assistant API</span>
          </div>
          <small>
            {threadId ? `Thread · ${threadId.slice(0, 8)}…` : "New thread"}
          </small>
        </div>

        <div className="chat-messages">
          {messages.map((m, i) => (
            <div className={`chat-message ${m.role}`} key={i}>
              <div className="chat-bubble-icon">
                {m.role === "assistant"
                  ? <Bot size={17}/>
                  : <MessageSquare size={16}/>}
              </div>
              <div className="chat-bubble">
                <small>{m.role === "assistant" ? "AI Recruiter" : "You"}</small>
                <p>{m.content}</p>
              </div>
            </div>
          ))}

          {sending && (
            <div className="chat-typing">AI Recruiter is thinking…</div>
          )}
          <div ref={bottom}/>
        </div>

        {error && <div className="error-message chat-error">{error}</div>}

        <form className="chat-composer" onSubmit={send}>
          <textarea
            rows="1"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                send(e);
              }
            }}
            placeholder="Ask about candidates, jobs or your recruitment pipeline..."
            maxLength="8000"
          />
          <button className="primary-button"
            disabled={sending || !input.trim()}>
            <Send size={17}/> Send
          </button>
        </form>

        <div className="chat-footnote">
          AI responses may need review. Actions that change recruitment records
          should be explicitly requested.
        </div>
      </div>
    </section>
  );
}
