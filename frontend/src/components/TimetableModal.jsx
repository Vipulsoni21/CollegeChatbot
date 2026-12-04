(function () {
  const { useEffect, useState } = React;
  window.CollegeBot = window.CollegeBot || {};

  function TimetableModal({ course, onClose }) {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
      let active = true;
      setLoading(true);
      fetch(`/api/timetable/${encodeURIComponent(course)}`)
        .then(async (res) => {
          const json = await res.json();
          if (!res.ok) throw new Error(json.detail || "Unable to load timetable");
          return json;
        })
        .then((json) => {
          if (active) setData(json);
        })
        .catch((err) => {
          if (active) setError(err.message);
        })
        .finally(() => {
          if (active) setLoading(false);
        });

      return () => {
        active = false;
      };
    }, [course]);

    return (
      <div className="modal-backdrop" onClick={onClose}>
        <div className="modal-card" onClick={(e) => e.stopPropagation()}>
          <div className="modal-header">
            <div>
              <h3>📅 Weekly Timetable — {course}</h3>
            </div>
            <button type="button" className="btn btn-ghost" onClick={onClose}>
              Close
            </button>
          </div>

          <div className="modal-body">
            {loading && <p>Loading timetable...</p>}
            {error && <div className="alert-error">{error}</div>}
            {!loading && !error && data && (
              <div className="timetable-wrap">
                <table className="timetable-table">
                  <thead>
                    <tr>
                      <th>Day</th>
                      {data.timeSlots.map((slot) => (
                        <th key={slot}>{slot}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.days.map((row) => (
                      <tr key={row.day}>
                        <td>
                          <strong>{row.day}</strong>
                        </td>
                        {row.isHoliday ? (
                          <td className="holiday-cell" colSpan={Math.max(1, data.timeSlots.length)}>
                            Holiday — No Classes Scheduled
                          </td>
                        ) : (
                          data.timeSlots.map((slot) => (
                            <td key={slot}>{row.slots[slot] || "—"}</td>
                          ))
                        )}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  window.CollegeBot.TimetableModal = TimetableModal;
})();
