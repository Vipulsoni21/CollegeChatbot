(function () {
  const { useState, useEffect } = React;
  window.CollegeBot = window.CollegeBot || {};

  const DEFAULT_LANGUAGES = [
    { name: "English", code: "en", bcp47: "en-US" },
    { name: "Hindi (हिन्दी)", code: "hi", bcp47: "hi-IN" },
  ];

  function formatTime() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function App() {
    const {
      LoginView,
      Sidebar,
      ChatArea,
      TimetableModal,
      FaqModal,
      audio,
    } = window.CollegeBot;

    const [student, setStudent] = useState(() => {
      try {
        const saved = localStorage.getItem("collegebot_student");
        return saved ? JSON.parse(saved) : null;
      } catch {
        return null;
      }
    });

    const [languages, setLanguages] = useState(DEFAULT_LANGUAGES);
    const [selectedLangName, setSelectedLangName] = useState("English");
    const [messages, setMessages] = useState([]);
    const [sending, setSending] = useState(false);
    const [autoSpeak, setAutoSpeak] = useState(false);
    const [theme, setTheme] = useState(() => localStorage.getItem("collegebot_theme") || "light");

    const [sidebarOpen, setSidebarOpen] = useState(false);
    const [showTimetable, setShowTimetable] = useState(false);
    const [showFaqs, setShowFaqs] = useState(false);

    useEffect(() => {
      document.documentElement.setAttribute("data-theme", theme);
      localStorage.setItem("collegebot_theme", theme);
    }, [theme]);

    useEffect(() => {
      fetch("/api/languages")
        .then((r) => r.json())
        .then((data) => {
          if (data.languages && data.languages.length > 0) {
            setLanguages(data.languages);
          }
        })
        .catch(() => {});
    }, []);

    const activeLanguage =
      languages.find((l) => l.name === selectedLangName) || languages[0];

    function handleLoginSuccess(studentData) {
      setStudent(studentData);
      localStorage.setItem("collegebot_student", JSON.stringify(studentData));
      setMessages([]);
    }

    function handleLogout() {
      audio.stopSpeaking();
      setStudent(null);
      setMessages([]);
      localStorage.removeItem("collegebot_student");
    }

    async function handleSendMessage(text) {
      if (!student || !text.trim()) return;
      const userMsg = {
        id: `${Date.now()}-u`,
        role: "user",
        content: text.trim(),
        time: formatTime(),
      };
      setMessages((prev) => [...prev, userMsg]);
      setSending(true);

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            username: student.username,
            message: text.trim(),
            language_name: activeLanguage.name,
            language_code: activeLanguage.code,
          }),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.detail || "Failed to get response.");
        }

        const botMsg = {
          id: `${Date.now()}-a`,
          role: "assistant",
          content: data.reply,
          time: formatTime(),
        };
        setMessages((prev) => [...prev, botMsg]);

        if (autoSpeak) {
          audio.speakText(data.reply, activeLanguage.code, activeLanguage.bcp47);
        }
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          {
            id: `${Date.now()}-err`,
            role: "assistant",
            content: `Sorry, something went wrong: ${err.message}`,
            time: formatTime(),
          },
        ]);
      } finally {
        setSending(false);
      }
    }

    if (!student) {
      return <LoginView onLoginSuccess={handleLoginSuccess} />;
    }

    return (
      <div className="app-shell">
        <Sidebar
          student={student}
          languages={languages}
          selectedLangName={selectedLangName}
          onLanguageChange={(langName) => {
            setSelectedLangName(langName);
            setSidebarOpen(false);
          }}
          autoSpeak={autoSpeak}
          onToggleAutoSpeak={() => setAutoSpeak((v) => !v)}
          theme={theme}
          onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
          onOpenTimetable={() => {
            setShowTimetable(true);
            setSidebarOpen(false);
          }}
          onOpenFaqs={() => {
            setShowFaqs(true);
            setSidebarOpen(false);
          }}
          onClearChat={() => {
            audio.stopSpeaking();
            setMessages([]);
            setSidebarOpen(false);
          }}
          onLogout={handleLogout}
          isOpen={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
        />

        <ChatArea
          student={student}
          messages={messages}
          sending={sending}
          activeLanguage={activeLanguage}
          onSendMessage={handleSendMessage}
          onSpeakMessage={(txt) =>
            audio.speakText(txt, activeLanguage.code, activeLanguage.bcp47)
          }
          onOpenMenu={() => setSidebarOpen(true)}
          onOpenTimetable={() => setShowTimetable(true)}
        />

        {showTimetable && (
          <TimetableModal
            course={student.course}
            onClose={() => setShowTimetable(false)}
          />
        )}

        {showFaqs && (
          <FaqModal
            onClose={() => setShowFaqs(false)}
            onAskQuestion={(q) => handleSendMessage(q)}
          />
        )}
      </div>
    );
  }

  const root = ReactDOM.createRoot(document.getElementById("root"));
  root.render(<App />);
})();
