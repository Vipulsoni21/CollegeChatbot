(function () {
  const { useEffect, useState } = React;
  window.CollegeBot = window.CollegeBot || {};

  function FaqModal({ onClose, onAskQuestion }) {
    const [faqs, setFaqs] = useState([]);
    const [query, setQuery] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
      fetch("/api/faqs")
        .then((r) => r.json())
        .then((data) => setFaqs(data.faqs || []))
        .catch(() => setFaqs([]))
        .finally(() => setLoading(false));
    }, []);

    const filtered = faqs.filter((item) => {
      const q = query.trim().toLowerCase();
      if (!q) return true;
      return (
        item.question.toLowerCase().includes(q) ||
        item.answer.toLowerCase().includes(q)
      );
    });

    return (
      <div className="modal-backdrop" onClick={onClose}>
        <div className="modal-card" onClick={(e) => e.stopPropagation()}>
          <div className="modal-header">
            <h3>❓ Campus FAQs Explorer</h3>
            <button type="button" className="btn btn-ghost" onClick={onClose}>
              Close
            </button>
          </div>
          <div className="modal-body">
            <input
              type="text"
              className="form-input"
              placeholder="Search FAQs (e.g. hostel, library, exam, scholarship)..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />

            {loading ? (
              <p style={{ marginTop: 16 }}>Loading FAQs...</p>
            ) : filtered.length === 0 ? (
              <p style={{ marginTop: 16, color: "var(--text-secondary)" }}>
                No FAQs matched "{query}".
              </p>
            ) : (
              <div className="faq-list">
                {filtered.map((item) => (
                  <div key={item.id} className="faq-item">
                    <div>
                      <div className="faq-q">{item.question}</div>
                      <div className="faq-a">{item.answer}</div>
                    </div>
                    <button
                      type="button"
                      className="btn btn-primary"
                      style={{ padding: "7px 12px", fontSize: "0.8rem", flexShrink: 0 }}
                      onClick={() => {
                        onAskQuestion(item.question);
                        onClose();
                      }}
                    >
                      Ask
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  window.CollegeBot.FaqModal = FaqModal;
})();
