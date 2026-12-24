
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";
import { formatAnswer, displaySources } from "./presentation.js";

// ==========================================
// CONFIGURATION
// ==========================================

const API_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000";

const STORAGE_KEY = "digital-twin-access-token";

// ==========================================
// STARTER QUESTIONS
// ==========================================

const STARTER_QUESTIONS = [
  "What is Bilawal’s current role and work experience?",
  "What experience does he have with Odoo and ERP development?",
  "What backend APIs has Bilawal developed?",
  "Explain Bilawal’s AI and RAG project.",
];

// ==========================================
// MAIN APPLICATION
// ==========================================

const GITHUB_URL = "https://github.com/Bilawalkhan775/digital-twin-ai";
const PORTFOLIO_URL = "https://bilawalkhan775.github.io/";
// Set VITE_LINKEDIN_URL in frontend/.env.local when the exact profile is known.
const LINKEDIN_URL = import.meta.env.VITE_LINKEDIN_URL || "https://www.linkedin.com/in/muhammad-bilawal-khan-ba7653376/";

function Icon({ name, size = 20 }) {
  const common = { width: size, height: size, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.8, strokeLinecap: "round", strokeLinejoin: "round", 'aria-hidden': true };
  const shapes = {
    chat: <><path d="M20 11.5a8 8 0 0 1-8 8 9 9 0 0 1-4-.9L3 20l1.4-5A8 8 0 1 1 20 11.5Z"/><path d="M8 11h.01M12 11h.01M16 11h.01"/></>,
    mic: <><rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5m-4 0h8"/></>,
    external: <><path d="M14 4h6v6M20 4l-9 9"/><path d="M20 13v6a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h6"/></>,
    globe: <><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/></>,
    plus: <path d="M12 5v14M5 12h14"/>,
    send: <><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></>,
    check: <path d="M5 12l4 4L19 6"/>,
    brain: <><path d="M12 5a4 4 0 0 0-7 1 4 4 0 0 0-2 6 4 4 0 0 0 3 7 4 4 0 0 0 6-2V5ZM12 5a4 4 0 0 1 7 1 4 4 0 0 1 2 6 4 4 0 0 1-3 7 4 4 0 0 1-6-2V5Z"/><path d="M12 8v9M7 8l2 2-2 2M17 8l-2 2 2 2"/></>,
    github: <><path d="M9 19c-4 1-4-2-6-2"/><path d="M9 22v-3a4 4 0 0 1-1-3c-4-1-5-4-5-7a6 6 0 0 1 2-4 5 5 0 0 1 0-3s2 0 4 2a13 13 0 0 1 7 0c2-2 4-2 4-2a5 5 0 0 1 0 3 6 6 0 0 1 2 4c0 3-1 6-5 7a4 4 0 0 1-1 3v3"/></>,
    linkedin: <><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7.5 10v7M7.5 7v.01M12 17v-7h3a3 3 0 0 1 3 3v4M12 13a3 3 0 0 1 3-3"/></>,
  };
  return <svg {...common}>{shapes[name]}</svg>;
}

function AssistantDetails({ message }) {
  const sources = displaySources(message.sources);
  if (!message.provider && sources.length === 0) return null;
  return (
    <div className="message-details">
      {message.provider && (
        <span className="provider-label">
          {message.provider === "firewall" ? "Portfolio scope" : `Powered by ${message.provider}`}
        </span>
      )}
      {sources.length > 0 && (
        <details className="sources">
          <summary>Retrieved references ({sources.length})</summary>
          <ol className="source-list">
            {sources.map(source => (
              <li key={source.number}>
                <strong>Source {source.number} · {source.section}</strong>
                <small>{source.file}</small>
              </li>
            ))}
          </ol>
          <p className="source-note">Retrieved profile passages, not independent fact checks.</p>
        </details>
      )}
    </div>
  );
}

function ChatMessage({ message }) {
  const assistant = message.role === "assistant";
  return (
    <div className={`message-row ${message.role}`}>
      <div className="message-avatar" aria-hidden="true">{assistant ? <Icon name="brain" size={21}/> : "U"}</div>
      <div className="message-content">
        <div className="message-author">{assistant ? "Digital Twin AI" : "You"}</div>
        <div className="message-text">
          {assistant ? (
            <ReactMarkdown remarkPlugins={[remarkGfm]} skipHtml disallowedElements={["img"]}
              components={{
                table: ({ children }) => <div className="markdown-table-wrapper" tabIndex={0} role="region" aria-label="Scrollable answer table"><table>{children}</table></div>,
                a: ({ children, href }) => <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>,
              }}>
              {formatAnswer(message.content)}
            </ReactMarkdown>
          ) : message.content}
        </div>
        {assistant && <AssistantDetails message={message}/>}
      </div>
    </div>
  );
}

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");

  const [accessToken, setAccessToken] = useState(
    () => localStorage.getItem(STORAGE_KEY) || null
  );

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [restoringHistory, setRestoringHistory] = useState(
    () => Boolean(localStorage.getItem(STORAGE_KEY))
  );

  const bottomRef = useRef(null);
  const inputRef = useRef(null);
  const activeRequest = useRef(null);
  const accessTokenRef = useRef(accessToken);
  const chatGenerationRef = useRef(0);
  const loadingRef = useRef(false);

  // ==========================================
  // TOKEN MANAGEMENT
  // ==========================================

  function updateAccessToken(token) {
    accessTokenRef.current = token;
    setAccessToken(token);

    if (token) {
      localStorage.setItem(STORAGE_KEY, token);
    } else {
      localStorage.removeItem(STORAGE_KEY);
    }
  }

  // ==========================================
  // AUTO SCROLL
  // ==========================================

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading, restoringHistory]);

  // ==========================================
  // RESTORE CONVERSATION HISTORY
  // ==========================================

  useEffect(() => {
    const savedToken = localStorage.getItem(STORAGE_KEY);

    if (!savedToken) {
      return;
    }

    const controller = new AbortController();
    const generation = chatGenerationRef.current;

    async function restoreHistory() {
      try {
        const response = await fetch(
          `${API_URL}/api/history`,
          {
            method: "GET",
            headers: {
              Authorization: `Bearer ${savedToken}`,
            },
            signal: controller.signal,
          }
        );

        if (controller.signal.aborted) return;

        if (generation !== chatGenerationRef.current) {
          return;
        }

        // Conversation expired or invalid.
        if (
          response.status === 401 ||
          response.status === 410
        ) {
          updateAccessToken(null);
          setMessages([]);
          return;
        }

        if (response.status === 429) {
          setError("Too many history requests. Wait a moment, then refresh.");
          return;
        }

        if (!response.ok) {
          throw new Error(
            `Could not restore chat history (HTTP ${response.status}).`
          );
        }

        const data = await response.json();

        if (controller.signal.aborted) return;

        if (generation !== chatGenerationRef.current) {
          return;
        }

        // Restore only valid messages.
        const restoredMessages = (
          Array.isArray(data.messages)
            ? data.messages
            : []
        ).filter(
          (message) =>
            (message.role === "user" ||
              message.role === "assistant") &&
            typeof message.content === "string"
        );

        setMessages(restoredMessages);

        if (data.access_token) {
          updateAccessToken(data.access_token);
        }
      } catch (err) {
        if (err.name !== "AbortError") {
          console.error(
            "History restoration failed:",
            err
          );

          setError(
            "Unable to restore your previous conversation. " +
              "Please check your connection and refresh."
          );
        }
      } finally {
        if (
          !controller.signal.aborted &&
          generation === chatGenerationRef.current
        ) {
          setRestoringHistory(false);
        }
      }
    }

    restoreHistory();

    return () => controller.abort();
  }, []);

  // ==========================================
  // CLEANUP ON UNMOUNT
  // ==========================================

  useEffect(() => {
    return () => {
      activeRequest.current?.abort();
    };
  }, []);

  // ==========================================
  // SEND MESSAGE
  // ==========================================

  async function sendMessage(questionText) {
    const question = questionText.trim();

    if (
      !question ||
      loadingRef.current ||
      restoringHistory
    ) {
      return;
    }

    loadingRef.current = true;

    const generation = chatGenerationRef.current;
    const token = accessTokenRef.current;

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: question,
      },
    ]);

    setInput("");
    setError("");
    setLoading(true);

    const controller = new AbortController();
    activeRequest.current = controller;

    try {
      const response = await fetch(
        `${API_URL}/api/chat`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...(token
              ? {
                  Authorization: `Bearer ${token}`,
                }
              : {}),
          },
          body: JSON.stringify({
            message: question,
          }),
          signal: controller.signal,
        }
      );

      if (controller.signal.aborted) return;

      if (generation !== chatGenerationRef.current) {
        return;
      }

      // Handle expired or invalid conversation.
      if (
        response.status === 401 ||
        response.status === 410
      ) {
        updateAccessToken(null);
        setMessages([]);
        setInput(question);
        setError("Your previous conversation expired. Send your question to start a new conversation.");

        return;
      }

      if (response.status === 429) {
        const retry = Number(response.headers.get("Retry-After"));
        // The request was rejected before storing a turn; restore its input.
        setMessages((previous) => previous.slice(0, -1));
        setInput(question);
        setError(retry > 0 ? `Too many requests. Try again in ${retry} seconds.` : "Too many requests. Please try again shortly.");
        return;
      }

      if (!response.ok) {
        throw new Error(
          `Unable to get a response (HTTP ${response.status}).`
        );
      }

      const data = await response.json();

      if (controller.signal.aborted) return;

      if (generation !== chatGenerationRef.current) {
        return;
      }

      // Save the new signed conversation token.
      if (data.access_token) {
        updateAccessToken(data.access_token);
      }

      // Display the AI answer.
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.answer,
          provider: data.provider,
          sources: data.sources || [],
        },
      ]);
    } catch (err) {
      if (err.name !== "AbortError") {
        console.error("Chat request failed:", err);
        if (generation !== chatGenerationRef.current) return;
        // Don't leave a failed optimistic message as an unanswered duplicate.
        setMessages(previous => previous.slice(0, -1));
        setInput(question);
        setError(
          err.message ||
            "Connection failed. Please try again."
        );
      }
    } finally {
      if (activeRequest.current === controller) {
        activeRequest.current = null;
        loadingRef.current = false;
        setLoading(false);
      }
    }
  }

  // ==========================================
  // NEW CHAT
  // ==========================================

  function startNewChat() {
    // Ignore any responses belonging to
    // the previous conversation.
    chatGenerationRef.current += 1;

    activeRequest.current?.abort();
    activeRequest.current = null;

    updateAccessToken(null);

    setMessages([]);
    setInput("");
    setError("");
    setLoading(false);
    setRestoringHistory(false);
    loadingRef.current = false;

    inputRef.current?.focus();
  }

  // ==========================================
  // FORM SUBMISSION
  // ==========================================

  function handleSubmit(event) {
    event.preventDefault();
    sendMessage(input);
  }

  // ==========================================
  // REDESIGNED INTERFACE
  // ==========================================
  const [selectedMode, setSelectedMode] = useState("chat");
  const links = [
    { label: "GitHub Repository", short: "GitHub", href: GITHUB_URL, icon: "github" },
    { label: "LinkedIn Profile", short: "LinkedIn", href: LINKEDIN_URL, icon: "linkedin" },
    { label: "Portfolio Website", short: "Portfolio", href: PORTFOLIO_URL, icon: "globe" },
  ];

  const linkContent = (link, compact = false) => <><Icon name={link.icon} size={compact ? 19 : 20}/><span>{compact ? link.short : link.label}</span><Icon name="external" size={15}/></>;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand"><div className="brand-mark"><Icon name="brain" size={38}/></div><strong>Digital Twin <span>AI</span></strong></div>
        <div className="profile-card">
          <div className="profile-avatar"><Icon name="brain" size={36}/></div>
          <h2>Muhammad Bilawal Khan</h2>
          <p>ERP Developer &amp; Project Coordinator</p><small>Odoo 18 · Backend · AI</small>
        </div>
        <nav className="side-nav" aria-label="Assistant modes">
          <button type="button" className={selectedMode === "chat" ? "nav-item active" : "nav-item"} onClick={() => setSelectedMode("chat")}><Icon name="chat"/> Chatbot</button>
          <button type="button" className={selectedMode === "voice" ? "nav-item active" : "nav-item"} onClick={() => setSelectedMode("voice")}><Icon name="mic"/> Voice Bot <span className="soon-badge">Coming Soon</span></button>
        </nav>
        <div className="sidebar-links"><div className="side-divider"/>{links.map(link => link.href ? <a key={link.label} href={link.href} target="_blank" rel="noopener noreferrer" className="side-link">{linkContent(link)}</a> : <div key={link.label} className="side-link disabled-link" title="LinkedIn URL not configured">{linkContent(link)}<span className="link-pending">Soon</span></div>)}</div>
        <div className="side-footer">AI-powered portfolio assistant</div>
      </aside>
      <div className="main-column">
        <header className="top-links">
          <span className="status-label">Muhammad Bilawal Khan · Professional portfolio</span>
          <div className="top-link-group">{links.map(link => link.href ? <a key={link.label} href={link.href} target="_blank" rel="noopener noreferrer" className="top-link">{linkContent(link,true)}</a> : <span key={link.label} className="top-link top-link-disabled" title="LinkedIn profile URL not configured">{linkContent(link,true)}</span>)}</div>
        </header>
        <div className="content-panel">
          <section className="hero-section">
            <div className="hero-icon"><Icon name="brain" size={47}/></div>
            <h1>Digital Twin <span>AI</span></h1>
            <p className="hero-subtitle">Explore Bilawal’s professional experience</p>
            <p className="hero-description">Ask about his skills, work history and technical projects.</p>
          </section>
          {selectedMode === "chat" ? (
            <section className="chat-window" aria-label="Chat with Digital Twin AI">
              <div className="chat-window-head"><span>AI Chat Assistant</span><button type="button" className="new-chat-button" onClick={startNewChat}><Icon name="plus" size={16}/> New Chat</button></div>
              <div className="chat-scroller">
                {restoringHistory ? <div className="empty-chat"><div className="typing-indicator"><span/><span/><span/></div><p>Restoring your conversation...</p></div>
                : messages.length === 0 ? <div className="empty-chat"><div className="assistant-greeting"><span className="greeting-avatar"><Icon name="brain" size={23}/></span><div><strong>Hello! I'm Digital Twin AI. 👋</strong><p>I’m Bilawal Khan’s AI portfolio assistant. Ask me about his work experience, ERP development, technical skills or projects.</p></div></div><div className="suggestion-list">{STARTER_QUESTIONS.map(question => <button type="button" key={question} onClick={() => sendMessage(question)} disabled={loading || restoringHistory}>{question}<span>↗</span></button>)}</div></div>
                : <div className="message-list" role="log" aria-live="polite" aria-label="Conversation">{messages.map((message, index) => <ChatMessage key={index} message={message}/>)}{loading && <div className="message-row assistant"><div className="message-avatar"><Icon name="brain" size={21}/></div><div className="message-content"><div className="typing-indicator"><span/><span/><span/></div></div></div>}<div ref={bottomRef}/></div>}
              </div>
              <footer className="chat-footer">{error && <div className="error-message" role="alert">{error}</div>}<form className="composer" onSubmit={handleSubmit}><textarea ref={inputRef} value={input} onChange={event => setInput(event.target.value)} onKeyDown={event => {if(event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing){event.preventDefault(); if(!loading && !restoringHistory) sendMessage(input);}}} aria-label="Your question about Bilawal" placeholder={restoringHistory ? "Restoring conversation..." : "Ask about Bilawal’s professional experience..."} rows={1} maxLength={2000} disabled={loading || restoringHistory}/><button type="submit" className="send-button" disabled={!input.trim() || loading || restoringHistory} aria-label="Send message"><Icon name="send" size={20}/></button></form><p className="disclaimer">AI-generated answers may be inaccurate. Messages are processed by AI providers and stored for conversation continuity. Avoid sharing confidential information.</p></footer>
            </section>
          ) : <section className="chat-window voice-panel"><div className="voice-orb"><Icon name="mic" size={54}/></div><span className="soon-badge">Coming Soon</span><h2>Voice conversations are on the way.</h2><p>Talk with Digital Twin AI naturally using your voice. This feature is in development.</p><button type="button" onClick={() => setSelectedMode("chat")}>Continue with Chatbot</button></section>}
        </div>
      </div>
    </div>
  );
}

export default App;
