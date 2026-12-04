from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DAYS_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


class LocalFaqMatcher:
    """TF-IDF + rule-based fallback matcher for student profile, timetable, and campus FAQs."""

    def __init__(self, faqs: list[dict]):
        self.faqs = faqs
        corpus = [f"{item['question']} {item['answer']}" for item in faqs]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english") if corpus else None
        self.matrix = self.vectorizer.fit_transform(corpus) if self.vectorizer else None

    def reply(self, user_query: str, student_data: dict, timetable: dict[str, str]) -> str:
        q_lower = user_query.lower().strip()

        # 1. Personal profile & fee queries
        if any(word in q_lower for word in ["fee status", "my fee", "my fees", "fees paid", "pending fee", "did i pay"]):
            status = student_data["fee_status"]
            note = (
                "Your fees are all cleared!"
                if status.lower() == "paid"
                else "Your fee payment is currently pending. Please submit it via the student portal before 15th December 2026."
            )
            return f"Hello {student_data['name']}, your fee status for **{student_data['course']}** is **{status}**. {note}"

        if any(word in q_lower for word in ["my course", "which course", "my branch", "my program", "my profile", "who am i", "my details"]):
            return (
                f"You are logged in as **{student_data['name']}** (`{student_data['username']}`), "
                f"enrolled in **{student_data['course']}**, with fee status **{student_data['fee_status']}**."
            )

        # 2. Day-specific or general timetable queries
        for day in DAYS_ORDER:
            if day.lower() in q_lower:
                sched = timetable.get(day, "No schedule found")
                if sched.lower() == "holiday":
                    return f"For **{student_data['course']}**, **{day}** is a **Holiday** — no classes scheduled."
                return f"Here is your **{day}** schedule for **{student_data['course']}**:\n{sched}"

        if any(word in q_lower for word in ["timetable", "schedule", "classes", "lecture", "class timing"]):
            if "exam" not in q_lower:
                lines = [f"- **{d}**: {timetable[d]}" for d in DAYS_ORDER if d in timetable]
                summary = "\n".join(lines)
                return (
                    f"Here is your weekly timetable for **{student_data['course']}** "
                    f"(you can also view it in the Timetable panel):\n{summary}"
                )

        # 3. Exact or TF-IDF FAQ matching
        for item in self.faqs:
            if item["question"].lower() == q_lower or (len(q_lower) >= 4 and item["question"].lower() in q_lower):
                return item["answer"]

        if self.vectorizer is not None and self.matrix is not None:
            query_vec = self.vectorizer.transform([q_lower])
            sims = cosine_similarity(query_vec, self.matrix).flatten()
            best_idx = int(sims.argmax())
            if sims[best_idx] >= 0.16:
                return self.faqs[best_idx]["answer"]

        # 4. Polite fallback
        return (
            "I couldn't find an exact match for that in the college FAQ database. "
            "You can ask me about your **fee status**, **course timetable**, **exam dates**, **library**, "
            "**hostel**, **scholarships**, **transport**, **assignments**, or **campus events**."
        )
