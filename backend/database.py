import sqlite3
from typing import Optional

from .config import DAYS_ORDER, DB_PATH


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_database() -> None:
    """Ensure SQLite tables and timetable records exist without pre-seeding users."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            fee_status TEXT,
            course TEXT
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS timetables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course TEXT NOT NULL,
            day TEXT NOT NULL,
            schedule TEXT NOT NULL
        )
        """
    )

    cursor.execute("SELECT COUNT(*) FROM timetables")
    if cursor.fetchone()[0] == 0:
        sample_timetables = [
            ("B.A. Economics", "Monday", "9:00-10:00: Political Science, 10:00-11:00: Mathematics, 11:00-12:00: Economics"),
            ("B.A. Economics", "Tuesday", "9:00-10:00: History, 10:00-11:00: Economics, 11:00-12:00: English"),
            ("B.A. Economics", "Wednesday", "Holiday"),
            ("B.A. Economics", "Thursday", "9:00-10:00: Political Science, 10:00-11:00: Mathematics, 11:00-12:00: Economics"),
            ("B.A. Economics", "Friday", "9:00-10:00: History, 10:00-11:00: Economics, 11:00-12:00: English"),
            ("B.A. Economics", "Saturday", "Holiday"),
            ("B.Tech CSE", "Monday", "9:00-10:00: Computer Networks, 10:00-11:00: Data Structures, 11:00-12:00: Physics"),
            ("B.Tech CSE", "Tuesday", "9:00-10:00: Algorithms, 10:00-11:00: Mathematics, 11:00-12:00: C Programming"),
            ("B.Tech CSE", "Wednesday", "9:00-10:00: Computer Networks, 10:00-11:00: Data Structures, 11:00-12:00: Physics"),
            ("B.Tech CSE", "Thursday", "9:00-10:00: Algorithms, 10:00-11:00: Mathematics, 11:00-12:00: C Programming"),
            ("B.Tech CSE", "Friday", "Holiday"),
            ("B.Tech CSE", "Saturday", "Holiday"),
            ("B.Sc Physics", "Monday", "9:00-10:00: Mechanics, 10:00-11:00: Electromagnetism, 11:00-12:00: Chemistry"),
            ("B.Sc Physics", "Tuesday", "9:00-10:00: Optics, 10:00-11:00: Thermodynamics, 11:00-12:00: Mathematics"),
            ("B.Sc Physics", "Wednesday", "9:00-10:00: Mechanics, 10:00-11:00: Electromagnetism, 11:00-12:00: Chemistry"),
            ("B.Sc Physics", "Thursday", "9:00-10:00: Optics, 10:00-11:00: Thermodynamics, 11:00-12:00: Mathematics"),
            ("B.Sc Physics", "Friday", "Holiday"),
            ("B.Sc Physics", "Saturday", "Holiday"),
        ]
        cursor.executemany(
            "INSERT INTO timetables (course, day, schedule) VALUES (?, ?, ?)",
            sample_timetables,
        )

    conn.commit()
    conn.close()


def authenticate_student(username: str, password: str) -> Optional[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT username, name, fee_status, course FROM students WHERE LOWER(username) = LOWER(?) AND password = ?",
        (username.strip(), password),
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def create_student(username: str, password: str, name: str, course: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students (username, password, name, fee_status, course) VALUES (?, ?, ?, ?, ?)",
        (username.strip(), password, name.strip(), "Pending", course),
    )
    conn.commit()
    conn.close()
    student = get_student_by_username(username)
    if not student:
        raise RuntimeError("Failed to retrieve newly created student.")
    return student


def get_student_by_username(username: str) -> Optional[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT username, name, fee_status, course FROM students WHERE LOWER(username) = LOWER(?)",
        (username.strip(),),
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_courses_list() -> list[str]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT course FROM timetables ORDER BY course")
    courses = [row["course"] for row in cursor.fetchall()]
    conn.close()
    return courses


def get_course_timetable_raw(course: str) -> dict[str, str]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT day, schedule FROM timetables WHERE course = ?", (course,))
    rows = cursor.fetchall()
    conn.close()
    return {row["day"]: row["schedule"] for row in rows}


def _parse_slot_entry(part: str) -> Optional[tuple[str, str]]:
    if ": " in part:
        time_range, subject = part.split(": ", 1)
        return time_range.strip(), subject.strip()
    if ":" in part:
        idx = part.rfind(":")
        return part[:idx].strip(), part[idx + 1 :].strip()
    return None


def _slot_sort_key(slot: str) -> tuple[int, int, str]:
    try:
        start_part = slot.split("-", 1)[0].strip()
        hour_str, min_str = start_part.split(":", 1)
        return (int(hour_str), int(min_str), slot)
    except Exception:
        return (99, 99, slot)


def build_structured_timetable(course: str) -> dict:
    raw = get_course_timetable_raw(course)
    all_slots: set[str] = set()
    parsed_days: dict[str, dict[str, str]] = {}

    for day, schedule in raw.items():
        if schedule.strip().lower() == "holiday":
            parsed_days[day] = {}
            continue
        slots_map: dict[str, str] = {}
        for part in schedule.split(","):
            parsed = _parse_slot_entry(part.strip())
            if parsed:
                time_range, subject = parsed
                slots_map[time_range] = subject
                all_slots.add(time_range)
        parsed_days[day] = slots_map

    sorted_slots = sorted(all_slots, key=_slot_sort_key)
    days_list = []
    for day in DAYS_ORDER:
        if day not in raw:
            continue
        is_holiday = raw[day].strip().lower() == "holiday"
        days_list.append(
            {
                "day": day,
                "isHoliday": is_holiday,
                "raw": raw[day],
                "slots": parsed_days.get(day, {}),
            }
        )

    return {
        "course": course,
        "timeSlots": sorted_slots,
        "days": days_list,
    }
