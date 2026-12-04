(function () {
  const { useState, useRef, useEffect } = React;
  window.CollegeBot = window.CollegeBot || {};

  const QUICK_PROMPTS = [
    "What is my fee status?",
    "What classes do I have on Monday?",
    "When is the exam timetable?",
    "Tell me about hostel room allotment",
  ];

  function renderFormattedText(text) {
    const parts = String(text || "").split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
    return parts.map((part, idx) => {
      if (part.startsWith("**") && part.endsWith("**")) {
        return <strong key={idx}>{part.slice(2, -2)}</strong>;
      }
      if (part.startsWith("`") && part.endsWith("`")) {
        return (
          <code
            key={idx}
            style={{
              background: "rgba(148, 163, 184, 0.2)",
              padding: "1px 5px",
              borderRadius: "4px",
              fontSize: "0.85em",
            }}
          >
            {part.slice(1, -1)}
          </code>
        );
      }
      return <React.Fragment key={idx}>{part}</React.Fragment>;
    });
  }

  function ChatArea({
    student,
    messages,
    sending,
    activeLanguage,
    onSendMessage,
    onSpeakMessage,
    onOpenMenu,
    onOpenTimetable,
  }) {
    const [input, setInput] = useState("");
    const [isRecording, setIsRecording] = useState(false);
    const [transcribing, setTranscribing] = useState(false);
    const [voiceError, setVoiceError] = useState("");
    const [recordSeconds, setRecordSeconds] = useState(0);

    const recorderRef = useRef(null);
    const timerRef = useRef(null);
    const speechRecRef = useRef(null);
    const scrollEndRef = useRef(null);

    useEffect(() => {
      if (scrollEndRef.current) {
        scrollEndRef.current.scrollIntoView({ behavior: "smooth" });
      }
    }, [messages, sending]);

    useEffect(() => {
      return () => {
        if (timerRef.current) clearInterval(timerRef.current);
      };
    }, []);

    function handleSubmit(e) {
      e.preventDefault();
      const trimmed = input.trim();
      if (!trimmed || sending || transcribing) return;
      setInput("");
      onSendMessage(trimmed);
    }

    async function handleToggleRecording() {
      setVoiceError("");
      if (!isRecording) {
        try {
          const recorder = await window.CollegeBot.audio.startWavRecorder();
          recorderRef.current = recorder;
          setIsRecording(true);
          setRecordSeconds(0);
          timerRef.current = setInterval(() => {
            setRecordSeconds((s) => s + 1);
          }, 1000);

          // Also run browser SpeechRecognition in parallel as an instant fallback if available
          const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
          if (SpeechRec) {
            try {
              const rec = new SpeechRec();
              rec.lang = activeLanguage.bcp47 || "en-US";
              rec.interimResults = false;
              rec.maxAlternatives = 1;
              rec._resultText = "";
              rec.onresult = (ev) => {
                if (ev.results && ev.results[0] && ev.results[0][0]) {
                  rec._resultText = ev.results[0][0].transcript;
                }
              };
              rec.start();
              speechRecRef.current = rec;
            } catch (_) {
              speechRecRef.current = null;
            }
          }
        } catch (err) {
          setVoiceError(err.message || "Could not access microphone.");
        }
      } else {
        if (timerRef.current) {
          clearInterval(timerRef.current);
          timerRef.current = null;
        }
        setIsRecording(false);
        setTranscribing(true);

        let browserTranscript = "";
        if (speechRecRef.current) {
          try {
            browserTranscript = speechRecRef.current._resultText || "";
            speechRecRef.current.stop();
          } catch (_) {}
          speechRecRef.current = null;
        }

        try {
          const wavBlob = await recorderRef.current.stop();
          recorderRef.current = null;

          const formData = new FormData();
          formData.append("audio", wavBlob, "voice.wav");
          formData.append("language_code", activeLanguage.code || "en");

          const res = await fetch("/api/stt", {
            method: "POST",
            body: formData,
          });
          if (res.ok) {
            const data = await res.json();
            if (data.text) {
              onSendMessage(data.text);
              return;
            }
          }
          if (browserTranscript) {
            onSendMessage(browserTranscript);
            return;
          }
          const errJson = await res.json().catch(() => ({}));
          throw new Error(errJson.detail || "Could not transcribe voice input.");
        } catch (err) {
          if (browserTranscript) {
            onSendMessage(browserTranscript);
          } else {
            setVoiceError(err.message || "Voice transcription failed.");
          }
        } finally {
          setTranscribing(false);
        }
      }
    }

    return (
      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button
              type="button"
              className="mobile-menu-btn"
              onClick={onOpenMenu}
              aria-label="Open menu"
            >
              ☰
            </button>
            <div>
              <div className="topbar-title">Welcome, {student.name}</div>
              <div className="topbar-sub">{student.course} • Student Assistant</div>
            </div>
          </div>

          <div className="topbar-right">
            <span className="pill-tag">{activeLanguage.name}</span>
            <button type="button" className="btn btn-ghost" onClick={onOpenTimetable}>
              📅 Timetable
            </button>
          </div>
        </header>

        <div className="chat-scroll">
          <div className="chat-container">
            {messages.length === 0 ? (
              <div className="welcome-empty">
                <div className="welcome-icon">🎓</div>
                <h2>How can I help you today, {student.name.split(" ")[0]}?</h2>
                <p>
                  Ask anything about your timetable, fee status, exams, library, hostel,
                  or campus facilities in <strong>{activeLanguage.name}</strong>.
                </p>
                <div className="suggestion-grid">
                  {QUICK_PROMPTS.map((q) => (
                    <button
                      key={q}
                      type="button"
                      className="suggestion-btn"
                      onClick={() => onSendMessage(q)}
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((msg) => (
                <div key={msg.id} className={`msg-row ${msg.role}`}>
                  <div className={`msg-avatar ${msg.role === "user" ? "user" : "bot"}`}>
                    {msg.role === "user" ? "You" : "🎓"}
                  </div>
                  <div className="msg-content-wrap">
                    <div className="msg-bubble">{renderFormattedText(msg.content)}</div>
                    <div className="msg-meta">
                      <span>{msg.time}</span>
                      {msg.role === "assistant" && (
                        <button
                          type="button"
                          className="speak-btn"
                          onClick={() => onSpeakMessage(msg.content)}
                          title="Listen to reply"
                        >
                          🔊 Speak
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}

            {sending && (
              <div className="msg-row assistant">
                <div className="msg-avatar bot">🎓</div>
                <div className="msg-content-wrap">
                  <div className="msg-bubble">
                    <div className="typing-dots">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              </div>
            )}
            <div ref={scrollEndRef} />
          </div>
        </div>

        <div className="composer-wrap">
          <div className="composer-inner">
            {isRecording && (
              <div className="voice-banner">
                <span>
                  <span className="pulse-dot"></span>
                  Recording voice ({recordSeconds}s)... Click stop when finished.
                </span>
                <button
                  type="button"
                  className="btn btn-primary"
                  style={{ padding: "4px 10px", fontSize: "0.78rem", background: "#dc2626" }}
                  onClick={handleToggleRecording}
                >
                  Stop & Send
                </button>
              </div>
            )}

            {voiceError && (
              <div className="alert-error" style={{ marginBottom: 10 }}>
                {voiceError}
              </div>
            )}

            <form className="composer-box" onSubmit={handleSubmit}>
              <button
                type="button"
                className={`icon-btn ${isRecording ? "recording" : ""}`}
                onClick={handleToggleRecording}
                disabled={sending || transcribing}
                title={isRecording ? "Stop recording" : "Speak your question"}
                aria-label="Voice input"
              >
                {isRecording ? "⏹" : "🎙️"}
              </button>

              <input
                type="text"
                className="composer-input"
                placeholder={
                  transcribing
                    ? "Transcribing your voice..."
                    : `Ask a question in ${activeLanguage.name}...`
                }
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={sending || transcribing}
              />

              <button
                type="submit"
                className="btn btn-primary"
                disabled={!input.trim() || sending || transcribing}
              >
                Send
              </button>
            </form>

            <div className="composer-hint">
              <span>Press Enter to send • Click 🎙️ for voice input</span>
              <span>{transcribing ? "Processing audio..." : "Ready"}</span>
            </div>
          </div>
        </div>
      </main>
    );
  }

  window.CollegeBot.ChatArea = ChatArea;
})();
