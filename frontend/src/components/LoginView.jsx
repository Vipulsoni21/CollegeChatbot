(function () {
  const { useState, useEffect } = React;
  window.CollegeBot = window.CollegeBot || {};

  function LoginView({ onLoginSuccess }) {
    const [mode, setMode] = useState("login");
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [name, setName] = useState("");
    const [course, setCourse] = useState("B.Tech CSE");
    const [courses, setCourses] = useState(["B.A. Economics", "B.Tech CSE", "B.Sc Physics"]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    useEffect(() => {
      fetch("/api/courses")
        .then((r) => (r.ok ? r.json() : null))
        .then((data) => {
          if (data && data.courses && data.courses.length > 0) {
            setCourses(data.courses);
            setCourse(data.courses[0]);
          }
        })
        .catch(() => {});
    }, []);

    async function handleSubmit(e) {
      e.preventDefault();
      setError("");
      setLoading(true);
      try {
        const endpoint = mode === "login" ? "/api/login" : "/api/register";
        const body =
          mode === "login"
            ? { username, password }
            : { username, password, name, course };

        const res = await fetch(endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.detail || "Authentication failed.");
        }
        onLoginSuccess(data.student);
      } catch (err) {
        setError(err.message || "Unable to connect to server.");
      } finally {
        setLoading(false);
      }
    }

    return (
      <div className="login-shell">
        <section className="login-hero">
          <div>
            <div className="brand-badge">
              <span>🎓</span>
              <span>Campus AI Voice Assistant</span>
            </div>
            <h1>Your Smart College Companion, In Any Language.</h1>
            <p>
              Access your personal timetable, fee status, exam schedules, and campus FAQs
              instantly using text or voice in 13 languages.
            </p>
            <div className="feature-grid">
              <div className="feature-pill">
                <strong>🌐 13 Languages</strong>
                <span>English, Hindi, Punjabi, Tamil, German & more</span>
              </div>
              <div className="feature-pill">
                <strong>🎙️ Voice Enabled</strong>
                <span>Speak naturally and hear instant audio replies</span>
              </div>
              <div className="feature-pill">
                <strong>📅 Live Timetable</strong>
                <span>Course-specific weekly schedule grid</span>
              </div>
              <div className="feature-pill">
                <strong>⚡ Instant Help</strong>
                <span>Personalized answers for FAQs, fees & schedules</span>
              </div>
            </div>
          </div>
          <div style={{ fontSize: "0.82rem", color: "#94a3b8" }}>
            College Voice Chatbot v2.0 • React UI + FastAPI
          </div>
        </section>

        <section className="login-panel">
          <div className="login-card">
            <div className="auth-tabs">
              <button
                type="button"
                className={`auth-tab ${mode === "login" ? "active" : ""}`}
                onClick={() => {
                  setMode("login");
                  setError("");
                }}
              >
                Student Login
              </button>
              <button
                type="button"
                className={`auth-tab ${mode === "register" ? "active" : ""}`}
                onClick={() => {
                  setMode("register");
                  setError("");
                }}
              >
                New Student
              </button>
            </div>

            <h2>{mode === "login" ? "Welcome back" : "Create student account"}</h2>
            <p className="login-subtitle">
              {mode === "login"
                ? "Sign in with your student credentials, or switch to New Student to register."
                : "Register to access personalized course schedules and FAQs."}
            </p>

            {error && <div className="alert-error">{error}</div>}

            <form onSubmit={handleSubmit}>
              {mode === "register" && (
                <>
                  <div className="form-group">
                    <label htmlFor="full-name">Full Name</label>
                    <input
                      id="full-name"
                      className="form-input"
                      type="text"
                      placeholder="e.g. Aarav Sharma"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="course-select">Course</label>
                    <select
                      id="course-select"
                      className="form-select"
                      value={course}
                      onChange={(e) => setCourse(e.target.value)}
                    >
                      {courses.map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                  </div>
                </>
              )}

              <div className="form-group">
                <label htmlFor="username">Username</label>
                <input
                  id="username"
                  className="form-input"
                  type="text"
                  placeholder="Enter username"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="password">Password</label>
                <input
                  id="password"
                  className="form-input"
                  type="password"
                  placeholder="Enter password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>

              <button type="submit" className="btn btn-primary btn-full" disabled={loading}>
                {loading
                  ? "Please wait..."
                  : mode === "login"
                  ? "Sign In to Assistant"
                  : "Create Account"}
              </button>
            </form>
          </div>
        </section>
      </div>
    );
  }

  window.CollegeBot.LoginView = LoginView;
})();
