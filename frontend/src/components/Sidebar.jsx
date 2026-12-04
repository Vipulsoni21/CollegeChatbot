(function () {
  window.CollegeBot = window.CollegeBot || {};

  function getInitials(name) {
    if (!name) return "ST";
    return name
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map((p) => p[0].toUpperCase())
      .join("");
  }

  function Sidebar({
    student,
    languages,
    selectedLangName,
    onLanguageChange,
    autoSpeak,
    onToggleAutoSpeak,
    theme,
    onToggleTheme,
    onOpenTimetable,
    onOpenFaqs,
    onClearChat,
    onLogout,
    isOpen,
    onClose,
  }) {
    const isPaid = (student.fee_status || "").toLowerCase() === "paid";

    return (
      <aside className={`sidebar ${isOpen ? "open" : ""}`}>
        <div className="sidebar-header">
          <div className="sidebar-brand">
            <div className="brand-icon">🎓</div>
            <span>CollegeBot</span>
          </div>
          <button
            type="button"
            className="mobile-menu-btn"
            style={{ background: "transparent", color: "#cbd5e1", borderColor: "rgba(255,255,255,0.16)" }}
            onClick={onClose}
            aria-label="Close sidebar"
          >
            ✕
          </button>
        </div>

        <div className="student-card">
          <div className="student-card-top">
            <div className="avatar-circle">{getInitials(student.name)}</div>
            <div>
              <div className="student-name">{student.name}</div>
              <div className="student-course">{student.course}</div>
            </div>
          </div>
          <div className="student-meta">
            <span>Fee Status</span>
            <span className={`status-badge ${isPaid ? "status-paid" : "status-pending"}`}>
              {student.fee_status}
            </span>
          </div>
        </div>

        <div className="sidebar-section">
          <div className="sidebar-label">Response Language</div>
          <select
            className="sidebar-select"
            value={selectedLangName}
            onChange={(e) => onLanguageChange(e.target.value)}
            aria-label="Select language"
          >
            {languages.map((lang) => (
              <option key={lang.name} value={lang.name}>
                {lang.name}
              </option>
            ))}
          </select>
        </div>

        <div className="sidebar-section">
          <div className="sidebar-label">Workspace</div>
          <div className="sidebar-nav">
            <button type="button" className="nav-btn" onClick={onOpenTimetable}>
              <span className="nav-btn-left">
                <span>📅</span>
                <span>Weekly Timetable</span>
              </span>
              <span className="toggle-pill">View</span>
            </button>

            <button type="button" className="nav-btn" onClick={onOpenFaqs}>
              <span className="nav-btn-left">
                <span>❓</span>
                <span>Browse FAQs</span>
              </span>
              <span className="toggle-pill">62</span>
            </button>

            <button type="button" className="nav-btn" onClick={onToggleAutoSpeak}>
              <span className="nav-btn-left">
                <span>🔊</span>
                <span>Auto-Speak Replies</span>
              </span>
              <span className={`toggle-pill ${autoSpeak ? "on" : ""}`}>
                {autoSpeak ? "ON" : "OFF"}
              </span>
            </button>

            <button type="button" className="nav-btn" onClick={onToggleTheme}>
              <span className="nav-btn-left">
                <span>{theme === "dark" ? "🌙" : "☀️"}</span>
                <span>Appearance</span>
              </span>
              <span className="toggle-pill">{theme === "dark" ? "Dark" : "Light"}</span>
            </button>
          </div>
        </div>

        <div className="sidebar-footer">
          <button type="button" className="nav-btn" onClick={onClearChat}>
            <span className="nav-btn-left">
              <span>🗑️</span>
              <span>Clear Conversation</span>
            </span>
          </button>
          <button type="button" className="logout-btn" onClick={onLogout}>
            Sign Out
          </button>
        </div>
      </aside>
    );
  }

  window.CollegeBot.Sidebar = Sidebar;
})();
